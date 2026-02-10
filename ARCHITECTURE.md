# Todo Web Application - System Architecture

## Overview

The Todo Web Application is a full-stack web application that allows multiple users to manage their personal todo lists with secure authentication and data isolation. The system follows a microservice-like architecture with clear separation of concerns between frontend, backend, and database layers.

## Architecture Diagram

```
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              CLIENT LAYER                                       │
├─────────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌──────────────────┐    ┌─────────────────────────────┐ │
│  │   Browser       │    │   Next.js App    │    │   Client-Side State Mgmt    │ │
│  │   (React)       │───▶│   (App Router)   │───▶│   (localStorage/session)    │ │
│  │                 │    │                  │    │                             │ │
│  └─────────────────┘    └──────────────────┘    └─────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                             AUTHENTICATION LAYER                                │
├─────────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌──────────────────┐    ┌─────────────────────────────┐ │
│  │   Better Auth   │───▶│   JWT Tokens     │───▶│   Secure Session Mgmt       │ │
│  │                 │    │   (HS256)        │    │   (HTTP-only cookies)       │ │
│  └─────────────────┘    └──────────────────┘    └─────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                              API LAYER                                          │
├─────────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌──────────────────┐    ┌─────────────────────────────┐ │
│  │   FastAPI       │───▶│   JWT Middleware │───▶│   Request/Response          │ │
│  │   Server        │    │   (Validation)   │    │   Processing                │ │
│  └─────────────────┘    └──────────────────┘    └─────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────────┘
                                    │
                                    ▼
┌─────────────────────────────────────────────────────────────────────────────────┐
│                             DATABASE LAYER                                      │
├─────────────────────────────────────────────────────────────────────────────────┤
│  ┌─────────────────┐    ┌──────────────────┐    ┌─────────────────────────────┐ │
│  │   Neon          │───▶│   SQLModel ORM   │───▶│   Data Validation &         │ │
│  │   PostgreSQL    │    │                  │    │   Relationships             │ │
│  └─────────────────┘    └──────────────────┘    └─────────────────────────────┘ │
└─────────────────────────────────────────────────────────────────────────────────┘
```

## Component Breakdown

### 1. Frontend (Next.js Application)

**Location**: `skills/Frontend-builder/`

**Technologies**:
- Next.js 16+ with App Router
- React 18+
- Tailwind CSS
- Axios for API communication

**Key Features**:
- Responsive UI components for all device sizes
- Client-side session management with JWT tokens
- Protected routes middleware
- Form validation and error handling
- Real-time todo management interface

**Structure**:
- `/app` - Next.js App Router pages
  - `/login` - User authentication page
  - `/register` - User registration page
  - `/dashboard` - Todo management interface
- `/middleware.js` - Route protection logic
- `/globals.css` - Global styling with Tailwind

### 2. Authentication Layer (Better Auth + JWT)

**Location**: `skills/auth-skill/`

**Technologies**:
- Better Auth
- jose library for JWT operations
- bcrypt for password hashing

**Key Features**:
- Secure user registration and login
- JWT token generation with configurable expiration
- Token verification middleware
- Password security with bcrypt hashing

**Components**:
- `auth.config.ts` - Better Auth configuration
- `jwt.utils.ts` - JWT token operations
- `auth.middleware.ts` - Authentication middleware

### 3. Backend API (FastAPI Application)

**Location**: `skills/backend-core/`

**Technologies**:
- FastAPI
- SQLModel ORM
- python-jose for JWT operations
- passlib for password hashing

**Key Features**:
- RESTful API endpoints
- JWT token verification middleware
- User data isolation enforcement
- Comprehensive error handling
- Automatic API documentation (OpenAPI/Swagger)

**Structure**:
- `main.py` - Application entry point
- `routes.py` - Todo management endpoints
- `auth_routes.py` - Authentication endpoints
- `middleware.py` - JWT verification middleware
- `models.py` - SQLModel database models
- `schemas.py` - Pydantic request/response schemas
- `database.py` - Database connection and session management
- `utils.py` - Utility functions (JWT operations, etc.)

### 4. Database Layer (Neon PostgreSQL)

**Location**: `skills/database-skill/`

**Technologies**:
- Neon Serverless PostgreSQL
- SQLModel ORM
- Alembic for migrations

**Key Features**:
- Serverless PostgreSQL for cost-effective scaling
- SQLModel for type-safe database operations
- Proper indexing for performance
- Foreign key constraints for data integrity
- Connection pooling optimized for serverless

**Models**:
- `User` - Stores user authentication information
- `Todo` - Stores todo items linked to users

## Security Architecture

### Authentication Flow
1. User registers/login via frontend forms
2. Credentials sent to backend authentication endpoints
3. Passwords verified against bcrypt hashes
4. JWT token generated with user ID and email
5. Token returned to frontend and stored securely
6. Subsequent API requests include token in Authorization header
7. Backend middleware verifies token validity and extracts user info

### Data Isolation
- All API endpoints verify user ownership of resources
- Database queries filter results by authenticated user ID
- Direct access to other users' data is prevented at both API and database levels
- Foreign key constraints enforce referential integrity

### Security Measures
- JWT tokens with configurable expiration
- Secure password hashing with bcrypt
- Input validation on both frontend and backend
- CORS configured to allow only trusted origins
- SQL injection prevention through ORM usage

## API Specification

### Authentication Endpoints
- `POST /auth/register` - Register new user
- `POST /auth/login` - Authenticate user and return JWT

### Todo Endpoints
- `GET /api/v1/todos/` - Retrieve authenticated user's todos
- `POST /api/v1/todos/` - Create new todo for authenticated user
- `PUT /api/v1/todos/{id}` - Update specific todo for authenticated user
- `DELETE /api/v1/todos/{id}` - Delete specific todo for authenticated user

## Deployment Architecture

### Recommended Infrastructure
- Frontend: Vercel (optimized for Next.js)
- Backend: AWS Lambda/Docker containers or similar serverless platform
- Database: Neon Serverless PostgreSQL
- Authentication: Self-hosted Better Auth

### Environment Configuration
The application supports different environments through environment variables:

**Frontend Variables**:
- `NEXT_PUBLIC_API_URL` - Backend API URL
- `NEXTAUTH_URL` - NextAuth base URL
- `NEXTAUTH_SECRET` - Secret for NextAuth

**Backend Variables**:
- `DATABASE_URL` - PostgreSQL database connection string
- `JWT_SECRET` - Secret key for JWT token signing
- `ALLOWED_ORIGINS` - Origins allowed for CORS
- `BETTER_AUTH_SECRET` - Secret for Better Auth

## Performance Considerations

### Database Optimization
- Connection pooling configured for serverless environments
- Proper indexing on frequently queried fields
- Efficient query patterns using SQLModel

### Frontend Performance
- Code splitting with Next.js App Router
- Lazy loading for non-critical components
- Optimized asset delivery

### Backend Performance
- FastAPI's asynchronous capabilities
- Efficient serialization with Pydantic
- Minimal overhead JWT verification

## Scalability Considerations

### Horizontal Scaling
- Stateless backend design allows for horizontal scaling
- Database connection pooling manages concurrent connections
- CDN-friendly frontend assets

### Vertical Scaling
- Neon Serverless PostgreSQL scales compute resources automatically
- Serverless backend can handle varying loads
- Frontend can be served from CDN globally

## Monitoring and Observability

### Logging
- Structured logging in JSON format
- Request/response logging for debugging
- Error logging with context

### Health Checks
- API health check endpoint
- Database connectivity verification
- External service dependency checks

## Development Workflow

### Local Development
1. Set up individual components separately
2. Use environment variables for configuration
3. Run frontend and backend independently
4. Use the integrated test suite for verification

### Testing Strategy
- Unit tests for individual components
- Integration tests for API endpoints
- End-to-end tests for user flows
- Security tests for authentication and authorization

## Maintenance and Updates

### Database Migrations
- Alembic for schema evolution
- Version-controlled migration scripts
- Rollback capabilities

### Dependency Management
- Regular updates of security-critical packages
- Automated vulnerability scanning
- Semantic versioning for predictable updates

## Conclusion

This architecture provides a secure, scalable, and maintainable foundation for the Todo Web Application. The clear separation of concerns allows for independent development and scaling of each component while maintaining security and performance standards.