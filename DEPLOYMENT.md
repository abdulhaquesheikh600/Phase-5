# Deployment Guide for Todo Web Application

## Overview

This guide provides instructions for deploying the Todo Web Application to production environments. The application consists of three main components that can be deployed independently:

1. Frontend (Next.js application)
2. Backend API (FastAPI application)
3. Database (Neon PostgreSQL)

## Prerequisites

Before deploying, ensure you have:

- Access to a Neon PostgreSQL database instance
- Domain names for frontend and backend (optional but recommended)
- SSL certificates (if not using platforms that provide them automatically)
- Secrets management solution for environment variables

## Deployment Options

### Option 1: Platform-as-a-Service (Recommended for MVP)

#### Frontend Deployment
Deploy the Next.js frontend to Vercel:

1. Create a Vercel account and connect your Git repository
2. Import your project
3. Set environment variables in the Vercel dashboard:
   ```
   NEXT_PUBLIC_API_URL=https://your-backend-domain.com
   ```
4. Deploy and verify the application

#### Backend Deployment
Deploy the FastAPI backend to Vercel, Railway, or Render:

1. Create an account on your chosen platform
2. Connect your Git repository
3. Set environment variables:
   ```
   DATABASE_URL=your_neon_postgres_connection_string
   JWT_SECRET=your_secure_jwt_secret
   ALLOWED_ORIGINS=["https://your-frontend-domain.vercel.app"]
   ```
4. Deploy and verify the API endpoints

#### Database Setup
Use Neon Serverless PostgreSQL:

1. Create a Neon account
2. Create a new project
3. Get the connection string from the Neon dashboard
4. Use this as your DATABASE_URL

### Option 2: Container-Based Deployment

#### Building Docker Images

1. Create a Dockerfile for the backend:
   ```Dockerfile
   FROM python:3.10-slim
   
   WORKDIR /app
   
   COPY skills/backend-core/requirements.txt .
   RUN pip install -r requirements.txt
   
   COPY skills/backend-core/ .
   
   EXPOSE 8000
   
   CMD ["uvicorn", "main:app", "--host", "0.0.0.0", "--port", "8000"]
   ```

2. Create a Dockerfile for the frontend:
   ```Dockerfile
   FROM node:18-alpine AS builder
   
   WORKDIR /app
   
   COPY skills/Frontend-builder/package*.json ./
   RUN npm install
   
   COPY skills/Frontend-builder/. .
   RUN npm run build
   
   FROM node:18-alpine
   
   WORKDIR /app
   
   ENV NODE_ENV=production
   
   COPY skills/Frontend-builder/package*.json ./
   RUN npm install --production
   
   COPY --from=builder /app/.next ./.next
   COPY --from=builder /app/public ./public
   COPY --from=builder /app/next.config.js ./next.config.js
   
   EXPOSE 3000
   
   CMD ["npm", "start"]
   ```

3. Build and push images to your container registry

#### Deployment with Kubernetes

1. Create Kubernetes manifests for each component
2. Set up secrets for environment variables
3. Deploy using kubectl or Helm charts
4. Configure ingress for routing

## Environment Configuration

### Production Environment Variables

#### Frontend (.env.production)
```
NEXT_PUBLIC_API_URL=https://api.yourdomain.com
NEXTAUTH_URL=https://yourdomain.com
NEXTAUTH_SECRET=your_production_secret
```

#### Backend (.env.production)
```
DATABASE_URL=postgresql://username:password@your-neon-db.neon.tech/dbname
JWT_SECRET=your_long_secure_random_string_for_production
ALLOWED_ORIGINS=["https://yourdomain.com", "https://www.yourdomain.com"]
BETTER_AUTH_SECRET=your_better_auth_secret
```

## Database Migration in Production

1. Before deploying new database schema changes, create a backup of your production database
2. Run migrations using Alembic:
   ```bash
   cd skills/database-skill
   alembic upgrade head
   ```
3. Verify the migration worked correctly
4. If issues arise, use rollback commands as needed

## Security Best Practices

### Secrets Management
- Never commit secrets to version control
- Use environment variables or secrets managers
- Rotate secrets regularly
- Use different secrets for different environments

### SSL/TLS
- Ensure HTTPS is enforced for all traffic
- Use HSTS headers
- Implement proper certificate management

### API Security
- Implement rate limiting
- Validate and sanitize all inputs
- Use proper authentication for all sensitive endpoints
- Monitor for suspicious activity

## Monitoring and Logging

### Application Monitoring
- Set up health check endpoints
- Monitor response times and error rates
- Track user authentication and authorization events
- Monitor database connection pools

### Logging
- Centralize logs using services like ELK stack or CloudWatch
- Log authentication events
- Log errors with sufficient context
- Implement log rotation

## Backup and Recovery

### Database Backups
- Enable automated backups in Neon
- Test restore procedures regularly
- Store backups in geographically diverse locations

### Application Backups
- Maintain version control for all code
- Backup environment configurations
- Document deployment procedures

## Troubleshooting Common Issues

### Database Connection Issues
- Verify DATABASE_URL is correct
- Check firewall rules
- Ensure Neon connection pooling settings are appropriate

### Authentication Problems
- Verify JWT_SECRET is consistent between frontend and backend
- Check that CORS settings allow the frontend domain
- Ensure authentication endpoints are accessible

### Performance Issues
- Monitor database query performance
- Check for N+1 query problems
- Verify proper indexing on database tables
- Monitor API response times

## Scaling Recommendations

### Traffic Scaling
- Frontend: Leverage CDN for static assets
- Backend: Use auto-scaling groups or serverless functions
- Database: Scale compute resources in Neon as needed

### Database Scaling
- Monitor query performance
- Add indexes as needed
- Consider read replicas for read-heavy workloads
- Optimize queries for efficiency

## Rollback Procedures

In case of deployment issues:

1. Identify the problematic deployment
2. Revert code changes in version control
3. If database changes were involved, run appropriate rollbacks
4. Deploy the previous stable version
5. Verify functionality
6. Investigate the issue before redeploying

## Conclusion

Following this deployment guide will help ensure a secure, scalable, and maintainable deployment of the Todo Web Application. Remember to regularly update dependencies, monitor application performance, and follow security best practices to maintain a healthy production environment.