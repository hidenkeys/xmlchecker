#!/bin/bash

echo "🚀 Deploying XML Pattern Checker to DigitalOcean..."

# Build and push Docker image
echo "📦 Building Docker image..."
docker build -t xml-pattern-checker .

# Tag for DigitalOcean Container Registry (replace 'your-registry' with your actual registry)
echo "🏷️  Tagging image..."
docker tag xml-pattern-checker registry.digitalocean.com/your-registry/xml-pattern-checker:latest

# Push to registry
echo "⬆️  Pushing to DigitalOcean Container Registry..."
docker push registry.digitalocean.com/your-registry/xml-pattern-checker:latest

echo "✅ Image pushed successfully!"
echo ""
echo "📋 Next steps:"
echo "1. Go to DigitalOcean Control Panel"
echo "2. Create a new App"
echo "3. Choose 'Container Image' as source"
echo "4. Use image: registry.digitalocean.com/your-registry/xml-pattern-checker:latest"
echo "5. Set port to 8000"
echo "6. Deploy!"