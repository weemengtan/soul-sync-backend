# Soul Sync Backend - Render.com Deployment Guide

## Overview
This guide will walk you through deploying the Soul Sync Backend to Render.com, including database setup, environment configuration, and deployment steps.

## Prerequisites
- A Render.com account
- Your Groq API key (for LLM functionality)
- Your frontend domain (for CORS configuration)

## Step 1: Prepare Your Repository
1. Ensure all changes are committed to your Git repository
2. Push to your main branch (Render will auto-deploy from this branch)

## Step 2: Create Services on Render.com

### 2.1 Create PostgreSQL Database
1. Go to Render Dashboard → New → PostgreSQL
2. Name: `soul-sync-postgres`
3. Database: `soulsync`
4. User: `soulsync`
5. Plan: Starter (or higher based on your needs)
6. Click "Create Database"

### 2.2 Create Redis Instance
1. Go to Render Dashboard → New → Redis
2. Name: `soul-sync-redis`
3. Plan: Starter (or higher based on your needs)
4. Click "Create Redis"

### 2.3 Create Web Service
1. Go to Render Dashboard → New → Web Service
2. Connect your Git repository
3. Name: `soul-sync-backend`
4. Environment: Python 3
5. Build Command: `pip install -r requirements.txt`
6. Start Command: `./deploy.sh`

## Step 3: Configure Environment Variables

In your web service, add these environment variables:

### Required Variables
```
ENVIRONMENT=production
DEBUG=false
LOG_LEVEL=INFO
LOG_FORMAT=json
SECRET_KEY=<generate-a-secure-random-string>
ALGORITHM=HS256
ACCESS_TOKEN_EXPIRE_MINUTES=30
CACHE_TTL=3600
LLM_CACHE_TTL=1800
LLM_PROVIDER=groq
GROQ_API_KEY=<your-groq-api-key>
GROQ_MODEL=llama-3.1-8b-instant
ALLOWED_ORIGINS=["https://your-frontend-domain.com"]
```

### Database Variables (Render will provide these)
```
DATABASE_URL=<render-postgres-connection-string>
DATABASE_SYNC_URL=<render-postgres-sync-connection-string>
```

### Redis Variables (Render will provide these)
```
REDIS_URL=<render-redis-connection-string>
```

## Step 4: Configure Service Dependencies

1. In your web service settings, add the PostgreSQL and Redis services as dependencies
2. This ensures they start before your web service

## Step 5: Deploy

1. Render will automatically deploy when you push to your main branch
2. Monitor the build logs for any errors
3. Check the health endpoint: `https://your-service.onrender.com/health`

## Step 6: Verify Deployment

1. **Health Check**: Visit `/health` endpoint
2. **API Documentation**: Visit `/docs` endpoint (if DEBUG is true)
3. **Database Connection**: Check logs for successful database connection
4. **Redis Connection**: Check logs for successful Redis connection

## Troubleshooting

### Common Issues

#### Database Connection Failed
- Verify DATABASE_URL is correct
- Check if PostgreSQL service is running
- Ensure database user has proper permissions

#### Redis Connection Failed
- Verify REDIS_URL is correct
- Check if Redis service is running

#### CORS Issues
- Verify ALLOWED_ORIGINS includes your frontend domain
- Check browser console for CORS errors

#### Build Failures
- Check requirements.txt for any missing dependencies
- Verify Python version compatibility
- Check build logs for specific error messages

### Logs
- View logs in Render Dashboard → Your Service → Logs
- Use `structlog` for structured logging in production

## Environment-Specific Configurations

### Development
- Set `ENVIRONMENT=development`
- Set `DEBUG=true`
- Use local database and Redis

### Staging
- Set `ENVIRONMENT=staging`
- Set `DEBUG=false`
- Use staging database and Redis

### Production
- Set `ENVIRONMENT=production`
- Set `DEBUG=false`
- Use production database and Redis
- Ensure all security measures are enabled

## Security Considerations

1. **SECRET_KEY**: Generate a strong, random secret key
2. **CORS**: Restrict ALLOWED_ORIGINS to your actual domains
3. **Database**: Use Render's managed PostgreSQL with SSL
4. **Redis**: Use Render's managed Redis with authentication
5. **Environment Variables**: Never commit sensitive data to Git

## Monitoring and Maintenance

1. **Health Checks**: Monitor `/health` endpoint
2. **Logs**: Use Render's log aggregation
3. **Database**: Monitor connection pool usage
4. **Performance**: Monitor response times and error rates

## Cost Optimization

1. **Starter Plans**: Use starter plans for development/testing
2. **Auto-sleep**: Enable auto-sleep for non-critical services
3. **Resource Monitoring**: Monitor actual usage vs. allocated resources

## Support

If you encounter issues:
1. Check Render's documentation
2. Review application logs
3. Verify environment variable configuration
4. Test locally with similar configuration
