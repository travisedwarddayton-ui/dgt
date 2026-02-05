#!/bin/bash

# CAE Calculator Service Startup Script
# Ensures services start from correct directories

echo "🚀 Starting CAE Calculator Services..."

# Stop any existing services
echo "🛑 Stopping existing services..."
lsof -ti:5000 | xargs -r kill -9 2>/dev/null
lsof -ti:5060 | xargs -r kill -9 2>/dev/null
sleep 2

# Start Backend API (from project root)
echo "🔧 Starting Backend API (Port 5000)..."
cd /home/user/cae_calculator
nohup python3 api_server.py > /tmp/backend.log 2>&1 &
BACKEND_PID=$!
echo "   Backend PID: $BACKEND_PID"
sleep 3

# Start Frontend (from static/ directory)
echo "🎨 Starting Frontend (Port 5060)..."
cd /home/user/cae_calculator/static
nohup python3 -m http.server 5060 --bind 0.0.0.0 > /tmp/frontend.log 2>&1 &
FRONTEND_PID=$!
echo "   Frontend PID: $FRONTEND_PID"
sleep 2

# Health checks
echo ""
echo "🔍 Health Checks..."
BACKEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:5000/api/health)
FRONTEND_STATUS=$(curl -s -o /dev/null -w "%{http_code}" http://localhost:5060)

echo "   Backend:  HTTP $BACKEND_STATUS"
echo "   Frontend: HTTP $FRONTEND_STATUS"

if [ "$BACKEND_STATUS" = "200" ] && [ "$FRONTEND_STATUS" = "200" ]; then
    echo ""
    echo "✅ All services started successfully!"
    echo ""
    echo "🌐 Public URLs:"
    echo "   Frontend:  https://5060-i705ermnx7ul4k325fi3o-c07dda5e.sandbox.novita.ai"
    echo "   Backend:   https://5000-i705ermnx7ul4k325fi3o-c07dda5e.sandbox.novita.ai"
    echo "   Health:    https://5000-i705ermnx7ul4k325fi3o-c07dda5e.sandbox.novita.ai/api/health"
else
    echo ""
    echo "❌ Service startup failed!"
    echo "   Check logs: /tmp/backend.log and /tmp/frontend.log"
    exit 1
fi
