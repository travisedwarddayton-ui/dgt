# TRA010 Implementation - API Endpoints Code

## Add these endpoints to `/home/user/cae_calculator/api_server.py`

Insert after the TRA050 endpoints (after line ~310):

```python
# ============================================================================
# TRA010 API ENDPOINTS - Tire Replacement Analysis
# ============================================================================

@app.route('/api/tra010/eligible', methods=['GET'])
def get_tra010_eligible():
    """Get all TRA010-eligible vehicles"""
    try:
        session_id = request.headers.get('X-Session-ID', '')
        
        # Query parameters for sorting
        sort_field = request.args.get('sort', 'estimated_cae_value_eur')
        sort_order = request.args.get('order', 'desc')
        
        sort_direction = DESCENDING if sort_order == 'desc' else ASCENDING
        
        query = {'eligible': True}
        if session_id:
            query['session_id'] = session_id
        
        vehicles = list(tra010_analysis_col.find(query).sort(sort_field, sort_direction))
        
        return jsonify({
            'success': True,
            'count': len(vehicles),
            'vehicles': serialize_mongo_docs(vehicles)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tra010/not-eligible', methods=['GET'])
def get_tra010_not_eligible():
    """Get all TRA010 not-eligible vehicles"""
    try:
        session_id = request.headers.get('X-Session-ID', '')
        
        query = {'eligible': False}
        if session_id:
            query['session_id'] = session_id
        
        vehicles = list(tra010_analysis_col.find(query))
        
        return jsonify({
            'success': True,
            'count': len(vehicles),
            'vehicles': serialize_mongo_docs(vehicles)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

@app.route('/api/tra010/top-opportunities', methods=['GET'])
def get_tra010_top_opportunities():
    """Get top TRA010 CAE opportunities"""
    try:
        session_id = request.headers.get('X-Session-ID', '')
        limit = int(request.args.get('limit', 5))
        
        query = {'eligible': True}
        if session_id:
            query['session_id'] = session_id
        
        opportunities = list(
            tra010_analysis_col.find(query)
            .sort('estimated_cae_value_eur', DESCENDING)
            .limit(limit)
        )
        
        return jsonify({
            'success': True,
            'count': len(opportunities),
            'opportunities': serialize_mongo_docs(opportunities)
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500

# ============================================================================
# COMBINED TRA050 + TRA010 SUMMARY
# ============================================================================

@app.route('/api/combined-summary', methods=['GET'])
def get_combined_summary():
    """Get combined TRA050 + TRA010 summary with total CAE potential"""
    try:
        session_id = request.headers.get('X-Session-ID', '')
        
        # Build query filter
        query = {}
        if session_id:
            query['session_id'] = session_id
        
        # TRA050 Summary
        tra050_eligible = tra050_analysis_col.count_documents({**query, 'eligible': True})
        tra050_pipeline = [
            {'$match': {**query, 'eligible': True}},
            {'$group': {
                '_id': None,
                'total_cae': {'$sum': '$estimated_cae_value_eur'},
                'total_kwh': {'$sum': '$estimated_kwh_savings'}
            }}
        ]
        tra050_agg = list(tra050_analysis_col.aggregate(tra050_pipeline))
        tra050_cae = tra050_agg[0]['total_cae'] if tra050_agg else 0
        tra050_kwh = tra050_agg[0]['total_kwh'] if tra050_agg else 0
        
        # TRA010 Summary
        tra010_eligible = tra010_analysis_col.count_documents({**query, 'eligible': True})
        tra010_pipeline = [
            {'$match': {**query, 'eligible': True}},
            {'$group': {
                '_id': None,
                'total_cae': {'$sum': '$estimated_cae_value_eur'},
                'total_kwh': {'$sum': '$estimated_kwh_savings'}
            }}
        ]
        tra010_agg = list(tra010_analysis_col.aggregate(tra010_pipeline))
        tra010_cae = tra010_agg[0]['total_cae'] if tra010_agg else 0
        tra010_kwh = tra010_agg[0]['total_kwh'] if tra010_agg else 0
        
        # Combined totals
        total_cae = tra050_cae + tra010_cae
        total_kwh = tra050_kwh + tra010_kwh
        
        # Total vehicles
        total_vehicles = vehicles_col.count_documents(query)
        
        return jsonify({
            'success': True,
            'summary': {
                'total_vehicles': total_vehicles,
                'tra050': {
                    'eligible': tra050_eligible,
                    'total_cae_eur': round(tra050_cae, 2),
                    'total_kwh_savings': round(tra050_kwh, 2)
                },
                'tra010': {
                    'eligible': tra010_eligible,
                    'total_cae_eur': round(tra010_cae, 2),
                    'total_kwh_savings': round(tra010_kwh, 2)
                },
                'combined': {
                    'total_cae_eur': round(total_cae, 2),
                    'total_kwh_savings': round(total_kwh, 2),
                    'stackable': True  # TRA050 + TRA010 can be combined
                }
            }
        })
    except Exception as e:
        return jsonify({'success': False, 'error': str(e)}), 500
```

## Also add the collection reference at the top of api_server.py:

After line ~30 where other collections are defined:

```python
tra010_analysis_col = db['tra010_analysis']
```

## Update the startup print statements:

In the `if __name__ == '__main__'` section, add:

```python
print(f\"   GET /api/tra010/eligible           - TRA010 eligible vehicles\")
print(f\"   GET /api/tra010/not-eligible       - TRA010 not eligible\")
print(f\"   GET /api/tra010/top-opportunities  - TRA010 top opportunities\")
print(f\"   GET /api/combined-summary          - Combined TRA050+TRA010\")
```
