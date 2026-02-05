# Dashboard endpoint implementation - to be integrated into api_server.py

@app.route('/api/dashboard', methods=['GET'])
def get_dashboard():
    """
    Mi Dashboard - Comprehensive fleet analysis with kilometraje discrepancy detection
    
    Returns:
    - Fleet overview metrics
    - Kilometraje real vs. declarado analysis
    - Maintenance planning (ITV, neumáticos, revisiones)
    - Fraud detection indicators
    - CAE calculation readiness
    """
    try:
        session_id = get_session_id()
        if not session_id:
            return jsonify({'success': False, 'error': 'Session ID required'}), 400
        
        db = get_db()
        
        # Get all vehicles for this session
        vehicles = list(db['vehicles'].find({'session_id': session_id}))
        
        if not vehicles:
            return jsonify({
                'success': True,
                'message': 'No vehicles found for this session',
                'dashboard': {
                    'fleet_overview': {},
                    'kilometraje_analysis': {},
                    'maintenance_planning': {},
                    'fraud_indicators': {},
                    'cae_readiness': {}
                }
            })
        
        # ===== FLEET OVERVIEW =====
        total_vehicles = len(vehicles)
        total_declared_km = sum(v.get('kilometros_anuales', 0) for v in vehicles)
        avg_declared_km = int(total_declared_km / total_vehicles) if total_vehicles > 0 else 0
        
        # Vehicle type distribution
        tipo_vehiculo_dist = {}
        for v in vehicles:
            tipo = v.get('tipo_vehiculo', 'Desconocido')
            tipo_vehiculo_dist[tipo] = tipo_vehiculo_dist.get(tipo, 0) + 1
        
        # ===== KILOMETRAJE ANALYSIS (CORE FEATURE) =====
        kilometraje_discrepancies = []
        total_km_declared = 0
        total_km_real = 0
        vehicles_with_discrepancy = 0
        fraud_suspects = []
        
        for v in vehicles:
            matricula = v.get('matricula', 'UNKNOWN')
            km_declared = v.get('kilometros_anuales', 0)
            km_itv = v.get('ultima_lectura_km', 0)  # From ITV reading
            fecha_itv = v.get('fecha_matriculacion', None)
            
            # Calculate real annual km based on ITV readings
            km_real = km_declared  # Default to declared
            discrepancy_pct = 0
            discrepancy_type = 'sin_datos'
            fraud_risk = 'low'
            
            if km_itv and km_itv > 0:
                # Estimate annual km from total odometer reading
                if fecha_itv:
                    try:
                        from datetime import datetime
                        if isinstance(fecha_itv, str):
                            fecha = datetime.strptime(fecha_itv, '%Y-%m-%d')
                        else:
                            fecha = fecha_itv
                        
                        years_since_matriculation = (datetime.now() - fecha).days / 365.25
                        if years_since_matriculation > 0:
                            km_real = int(km_itv / years_since_matriculation)
                            
                            # Calculate discrepancy
                            if km_declared > 0:
                                discrepancy_pct = int(((km_real - km_declared) / km_declared) * 100)
                                
                                # Categorize discrepancy
                                if abs(discrepancy_pct) <= 10:
                                    discrepancy_type = 'normal'
                                elif discrepancy_pct > 10 and discrepancy_pct <= 30:
                                    discrepancy_type = 'sobrestimado'
                                elif discrepancy_pct < -10 and discrepancy_pct >= -30:
                                    discrepancy_type = 'subestimado'
                                    fraud_risk = 'medium'
                                elif discrepancy_pct < -30:
                                    discrepancy_type = 'manipulacion_posible'
                                    fraud_risk = 'high'
                                    fraud_suspects.append({
                                        'matricula': matricula,
                                        'km_declared': km_declared,
                                        'km_real': km_real,
                                        'discrepancy_pct': discrepancy_pct
                                    })
                                elif discrepancy_pct > 30:
                                    discrepancy_type = 'sobrestimado_alto'
                    except Exception as e:
                        print(f"Error calculating km for {matricula}: {e}")
            
            total_km_declared += km_declared
            total_km_real += km_real
            
            if abs(discrepancy_pct) > 10:
                vehicles_with_discrepancy += 1
                kilometraje_discrepancies.append({
                    'matricula': matricula,
                    'km_declared': km_declared,
                    'km_real': km_real,
                    'km_itv': km_itv,
                    'discrepancy_pct': discrepancy_pct,
                    'discrepancy_type': discrepancy_type,
                    'fraud_risk': fraud_risk,
                    'tipo_vehiculo': v.get('tipo_vehiculo', 'Desconocido'),
                    'marca': v.get('marca', 'N/A'),
                    'modelo': v.get('modelo_version', 'N/A')
                })
        
        # Sort by absolute discrepancy (worst first)
        kilometraje_discrepancies.sort(key=lambda x: abs(x['discrepancy_pct']), reverse=True)
        
        kilometraje_analysis = {
            'total_km_declared': total_km_declared,
            'total_km_real': total_km_real,
            'avg_km_declared': int(total_km_declared / total_vehicles) if total_vehicles > 0 else 0,
            'avg_km_real': int(total_km_real / total_vehicles) if total_vehicles > 0 else 0,
            'vehicles_with_discrepancy': vehicles_with_discrepancy,
            'discrepancy_rate': int((vehicles_with_discrepancy / total_vehicles) * 100) if total_vehicles > 0 else 0,
            'top_discrepancies': kilometraje_discrepancies[:10],  # Top 10 worst cases
            'fraud_suspects': fraud_suspects
        }
        
        # ===== MAINTENANCE PLANNING =====
        maintenance_alerts = []
        itv_vencidas = 0
        itv_proximas = 0  # Next 60 days
        neumaticos_desgaste_alto = 0
        
        from datetime import datetime, timedelta
        today = datetime.now()
        sixty_days = today + timedelta(days=60)
        
        for v in vehicles:
            matricula = v.get('matricula', 'UNKNOWN')
            fecha_caducidad_itv = v.get('fecha_caducidad_itv', None)
            
            # ITV caducidad check
            if fecha_caducidad_itv:
                try:
                    if isinstance(fecha_caducidad_itv, str):
                        caducidad = datetime.strptime(fecha_caducidad_itv, '%Y-%m-%d')
                    else:
                        caducidad = fecha_caducidad_itv
                    
                    if caducidad < today:
                        itv_vencidas += 1
                        maintenance_alerts.append({
                            'matricula': matricula,
                            'tipo': 'ITV_VENCIDA',
                            'prioridad': 'ALTA',
                            'fecha_caducidad': caducidad.strftime('%Y-%m-%d'),
                            'dias_vencidos': (today - caducidad).days,
                            'mensaje': f'ITV vencida hace {(today - caducidad).days} días'
                        })
                    elif caducidad < sixty_days:
                        itv_proximas += 1
                        maintenance_alerts.append({
                            'matricula': matricula,
                            'tipo': 'ITV_PROXIMA',
                            'prioridad': 'MEDIA',
                            'fecha_caducidad': caducidad.strftime('%Y-%m-%d'),
                            'dias_restantes': (caducidad - today).days,
                            'mensaje': f'ITV vence en {(caducidad - today).days} días'
                        })
                except Exception as e:
                    print(f"Error checking ITV for {matricula}: {e}")
            
            # Neumáticos check based on km
            km_total = v.get('ultima_lectura_km', 0)
            if km_total > 40000:  # Typical tire lifespan
                km_desde_ultimo_cambio = km_total % 40000
                if km_desde_ultimo_cambio > 35000:
                    neumaticos_desgaste_alto += 1
                    maintenance_alerts.append({
                        'matricula': matricula,
                        'tipo': 'NEUMATICOS',
                        'prioridad': 'MEDIA',
                        'km_desde_ultimo_cambio': km_desde_ultimo_cambio,
                        'mensaje': f'Neumáticos cerca de fin de vida útil ({km_desde_ultimo_cambio:,} km)'
                    })
        
        # Sort maintenance alerts by priority
        priority_order = {'ALTA': 0, 'MEDIA': 1, 'BAJA': 2}
        maintenance_alerts.sort(key=lambda x: priority_order.get(x['prioridad'], 3))
        
        maintenance_planning = {
            'itv_vencidas': itv_vencidas,
            'itv_proximas': itv_proximas,
            'neumaticos_desgaste_alto': neumaticos_desgaste_alto,
            'total_alerts': len(maintenance_alerts),
            'alerts': maintenance_alerts[:20]  # Top 20 most urgent
        }
        
        # ===== FRAUD DETECTION INDICATORS =====
        high_risk_count = len(fraud_suspects)
        medium_risk_count = len([d for d in kilometraje_discrepancies if d['fraud_risk'] == 'medium'])
        
        fraud_indicators = {
            'high_risk_vehicles': high_risk_count,
            'medium_risk_vehicles': medium_risk_count,
            'fraud_detection_rate': int(((high_risk_count + medium_risk_count) / total_vehicles) * 100) if total_vehicles > 0 else 0,
            'suspects': fraud_suspects[:10],  # Top 10 suspects
            'recommendations': []
        }
        
        if high_risk_count > 0:
            fraud_indicators['recommendations'].append({
                'tipo': 'INSPECCION_URGENTE',
                'mensaje': f'{high_risk_count} vehículos con alta sospecha de manipulación de cuentakilómetros',
                'accion': 'Realizar inspección física y verificar historial de ITV'
            })
        
        if medium_risk_count > 0:
            fraud_indicators['recommendations'].append({
                'tipo': 'VERIFICACION',
                'mensaje': f'{medium_risk_count} vehículos con discrepancias moderadas',
                'accion': 'Revisar declaraciones y lecturas ITV'
            })
        
        # ===== CAE READINESS =====
        # Check how many vehicles have accurate km data for CAE calculations
        vehicles_ready_for_cae = 0
        vehicles_need_km_correction = 0
        
        for v in vehicles:
            km_declared = v.get('kilometros_anuales', 0)
            if km_declared > 0 and km_declared < 100000:  # Reasonable annual km
                vehicles_ready_for_cae += 1
            else:
                vehicles_need_km_correction += 1
        
        cae_readiness = {
            'vehicles_ready': vehicles_ready_for_cae,
            'vehicles_need_correction': vehicles_need_km_correction,
            'readiness_rate': int((vehicles_ready_for_cae / total_vehicles) * 100) if total_vehicles > 0 else 0,
            'estimated_total_cae': 0,  # Will be calculated if TRA050 analysis exists
            'tra050_eligible_count': db['tra050_analysis'].count_documents({
                'session_id': session_id,
                'eligible': True
            })
        }
        
        # Calculate estimated CAE if analysis exists
        tra050_eligible = list(db['tra050_analysis'].find({
            'session_id': session_id,
            'eligible': True
        }))
        
        if tra050_eligible:
            total_cae = sum(v.get('estimated_cae_eur', 0) for v in tra050_eligible)
            cae_readiness['estimated_total_cae'] = int(total_cae)
        
        # ===== FLEET OVERVIEW =====
        fleet_overview = {
            'total_vehicles': total_vehicles,
            'avg_declared_km': avg_declared_km,
            'tipo_vehiculo_distribution': tipo_vehiculo_dist,
            'total_declared_km': total_km_declared,
            'total_real_km': total_km_real
        }
        
        # ===== FINAL RESPONSE =====
        return jsonify({
            'success': True,
            'session_id': session_id,
            'dashboard': {
                'fleet_overview': fleet_overview,
                'kilometraje_analysis': kilometraje_analysis,
                'maintenance_planning': maintenance_planning,
                'fraud_indicators': fraud_indicators,
                'cae_readiness': cae_readiness
            }
        })
        
    except Exception as e:
        print(f"⚠️ Dashboard error: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'success': False, 'error': str(e)}), 500

