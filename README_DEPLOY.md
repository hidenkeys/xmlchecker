# Deploy XML Pattern Checker to DigitalOcean

## Method 1: DigitalOcean App Platform (Recommended)

### Step 1: Push to GitHub
```bash
git init
git add .
git commit -m "Initial commit"
git remote add origin https://github.com/yourusername/xml-pattern-checker.git
git push -u origin main
```

### Step 2: Deploy on DigitalOcean
1. Go to [DigitalOcean Apps](https://cloud.digitalocean.com/apps)
2. Click "Create App"
3. Choose "GitHub" as source
4. Select your repository
5. DigitalOcean will auto-detect Python and use the settings from `app.yaml`
6. Click "Next" → "Next" → "Create Resources"

## Method 2: Docker Container

### Step 1: Install Docker and doctl
```bash
# Install Docker (if not installed)
brew install docker

# Install DigitalOcean CLI
brew install doctl

# Authenticate with DigitalOcean
doctl auth init
```

### Step 2: Create Container Registry
```bash
# Create registry (replace 'your-registry' with your preferred name)
doctl registry create your-registry
```

### Step 3: Build and Deploy
```bash
# Login to registry
doctl registry login

# Update deploy.sh with your registry name
# Then run:
chmod +x deploy.sh
./deploy.sh
```

### Step 4: Create DigitalOcean App
1. Go to DigitalOcean Control Panel
2. Apps → Create App
3. Choose "DigitalOcean Container Registry"
4. Select your image: `registry.digitalocean.com/your-registry/xml-pattern-checker:latest`
5. Set HTTP port to `8000`
6. Deploy!

## Method 3: Simple Droplet

### Step 1: Create Droplet
1. Create Ubuntu 22.04 droplet
2. SSH into droplet

### Step 2: Setup
```bash
# Update system
sudo apt update && sudo apt upgrade -y

# Install Python
sudo apt install python3 python3-pip -y

# Upload your files
scp -r . root@your-droplet-ip:/app/

# Install dependencies
cd /app
pip3 install -r requirements.txt

# Run the app
python3 xml_checker_web.py
```

## Access Your App
- App Platform: `https://your-app-name.ondigitalocean.app`
- Container/Droplet: `http://your-ip:8000`

## Environment Variables
- `PORT`: Server port (default: 8000)
- `HOST`: Server host (default: 0.0.0.0)

## Cost Estimate
- **App Platform**: ~$5/month (Basic plan)
- **Container Registry**: ~$5/month (Basic plan)
- **Droplet**: ~$4/month (Basic droplet)