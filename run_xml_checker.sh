#!/bin/bash

echo "🚀 Starting XML Pattern Checker..."

# Copy XML files to the same directory as executable
cp *.xml dist/ 2>/dev/null

# Change to dist directory
cd dist

# Run the executable
echo "🌐 Starting web server..."
./XMLPatternChecker &

# Get the process ID
PID=$!

# Wait a moment for server to start
sleep 3

# Try to open browser
if command -v open >/dev/null 2>&1; then
    echo "🌐 Opening browser..."
    open "http://localhost:8000" 2>/dev/null || open "http://localhost:8001" 2>/dev/null || open "http://localhost:8234" 2>/dev/null
elif command -v xdg-open >/dev/null 2>&1; then
    xdg-open "http://localhost:8000" 2>/dev/null
fi

echo "✅ XML Pattern Checker is running!"
echo "📱 If browser didn't open automatically, go to: http://localhost:8000"
echo "🛑 Press Ctrl+C to stop"

# Wait for user to stop
trap "echo '👋 Stopping...'; kill $PID 2>/dev/null; exit" INT
wait $PID