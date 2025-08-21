# 🐳 Docker Deployment Guide

This guide covers running the Gemini Code Assistant using Docker for both development and production environments.

## 📋 Prerequisites

- Docker 20.10+ and Docker Compose 2.0+
- Your Gemini API key from [Google AI Studio](https://aistudio.google.com/app/apikey)

## 🚀 Quick Start

### 1. Environment Setup

Create a `.env` file with your configuration:

```bash
# Required
GEMINI_API_KEY=your_gemini_api_key_here
SECRET_KEY=your_secret_key_for_sessions

# Optional (with defaults)
GEMINI_MODEL=gemini-2.0-flash
PORT=8000
DEBUG=false
LOG_LEVEL=INFO
MAX_HISTORY_LENGTH=10
CONTEXT_WINDOW=3
MAX_MESSAGE_LENGTH=2000
```

### 2. Development Environment

For local development with hot reload:

```bash
# Start development server
docker-compose up -d

# View logs
docker-compose logs -f

# Stop services
docker-compose down
```

Access the application at: **http://localhost:8000**

### 3. Production Environment

For production deployment:

```bash
# Start production services
docker-compose -f docker-compose.prod.yml up -d

# With nginx reverse proxy
docker-compose -f docker-compose.prod.yml --profile nginx up -d

# View logs
docker-compose -f docker-compose.prod.yml logs -f

# Stop services
docker-compose -f docker-compose.prod.yml down
```

## 🏗️ Docker Files Overview

### Dockerfiles

- **`Dockerfile`** - Production-optimized multi-stage build
- **`Dockerfile.dev`** - Development with hot reload and dev tools
- **`.dockerignore`** - Optimizes build context

### Docker Compose Files

- **`docker-compose.yml`** - Development environment
- **`docker-compose.prod.yml`** - Production environment with optional nginx

## 🔧 Development Environment

### Features

- **Hot Reload**: Code changes are automatically reflected
- **Debug Mode**: Enhanced logging and error details
- **Volume Mounts**: Source code and logs are mounted for persistence
- **Development Dependencies**: Includes testing and linting tools

### Commands

```bash
# Build and start
docker-compose up --build

# Run in background
docker-compose up -d

# View application logs
docker-compose logs code-assistant-dev

# Execute commands in container
docker-compose exec code-assistant-dev bash

# Install new dependencies
docker-compose exec code-assistant-dev uv add package-name

# Run tests
docker-compose exec code-assistant-dev python -m pytest

# Stop and remove
docker-compose down -v
```

## 🚀 Production Environment

### Features

- **Optimized Build**: Multi-stage build for smaller image size
- **Security**: Non-root user, read-only filesystem, resource limits
- **Health Checks**: Automatic health monitoring
- **Optional Nginx**: Reverse proxy with rate limiting and SSL support

### Basic Production Deployment

```bash
# Set production environment variables
export GEMINI_API_KEY="your_api_key"
export SECRET_KEY="$(openssl rand -hex 32)"

# Start production stack
docker-compose -f docker-compose.prod.yml up -d

# Check health
curl http://localhost:8000/api/health
```

### Production with Nginx

```bash
# Start with nginx reverse proxy
docker-compose -f docker-compose.prod.yml --profile nginx up -d

# Configure SSL (optional)
# 1. Place SSL certificates in ./ssl/ directory
# 2. Uncomment HTTPS server block in nginx.conf
# 3. Restart nginx service
```

### Production Environment Variables

```bash
# Required
GEMINI_API_KEY=your_api_key
SECRET_KEY=your_secret_key

# Optional Production Settings
PORT=8000
LOG_LEVEL=INFO
LOG_FILE=/app/logs/app.log
NGINX_PORT=80
NGINX_SSL_PORT=443
```

## 🔍 Monitoring & Logs

### Health Checks

Both development and production include automatic health checks:

```bash
# Check container health
docker ps

# Manual health check
curl http://localhost:8000/api/health
```

### Logs

```bash
# View all logs
docker-compose logs

# Follow logs in real-time
docker-compose logs -f

# View specific service logs
docker-compose logs code-assistant-dev

# Production logs
docker-compose -f docker-compose.prod.yml logs -f
```

### Log Persistence

Logs are persisted in the `./logs` directory when `LOG_FILE` is configured.

## 🛠️ Customization

### Custom Configuration

Override default settings in `.env` file:

```bash
# Custom model
GEMINI_MODEL=gemini-1.5-pro

# Increase context window
CONTEXT_WINDOW=5
MAX_HISTORY_LENGTH=20

# Custom logging
LOG_LEVEL=DEBUG
LOG_FILE=/app/logs/debug.log
```

### Volume Customization

Modify `docker-compose.yml` for custom volume mounts:

```yaml
volumes:
  - ./custom-config:/app/config
  - ./custom-logs:/app/logs
  - ./custom-static:/app/static
```

### Network Configuration

Both environments create isolated networks:

- Development: `code-assistant-network`
- Production: `code-assistant-prod-network`

## 🔒 Security Considerations

### Production Security Features

- **Non-root user**: Application runs as `appuser`
- **Read-only filesystem**: Container filesystem is read-only
- **Resource limits**: Memory and CPU limits applied
- **Security options**: `no-new-privileges` enabled
- **Network isolation**: Services run in isolated network

### SSL/TLS Setup

For HTTPS in production:

1. Obtain SSL certificates
2. Place in `./ssl/` directory:
   ```
   ssl/
   ├── cert.pem
   └── key.pem
   ```
3. Uncomment HTTPS server block in `nginx.conf`
4. Restart services

### Environment Security

- Store sensitive data in `.env` file (never commit to git)
- Use strong `SECRET_KEY` (generate with `openssl rand -hex 32`)
- Regularly rotate API keys and secrets

## 🐛 Troubleshooting

### Common Issues

**Port already in use:**
```bash
# Check what's using the port
lsof -i :8000

# Use different port
PORT=8001 docker-compose up
```

**Permission issues:**
```bash
# Fix volume permissions
sudo chown -R $(id -u):$(id -g) ./logs
```

**Container won't start:**
```bash
# Check logs for errors
docker-compose logs

# Check container status
docker ps -a

# Remove and rebuild
docker-compose down -v
docker-compose up --build
```

**API key issues:**
```bash
# Verify environment variables
docker-compose exec code-assistant-dev env | grep GEMINI
```

### Performance Tuning

**For high-traffic production:**

```yaml
# In docker-compose.prod.yml
deploy:
  resources:
    limits:
      memory: 1G
      cpus: '2.0'
    reservations:
      memory: 512M
      cpus: '1.0'
```

**Nginx optimizations:**
- Adjust worker processes in `nginx.conf`
- Configure appropriate rate limits
- Enable caching for static content

## 📚 Additional Resources

- [Docker Documentation](https://docs.docker.com/)
- [Docker Compose Documentation](https://docs.docker.com/compose/)
- [FastAPI Docker Documentation](https://fastapi.tiangolo.com/deployment/docker/)
- [Nginx Docker Documentation](https://hub.docker.com/_/nginx)

For more help, check the main [README.md](README.md) or create an issue on GitHub.
