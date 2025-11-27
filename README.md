# EHR Integration Server

A standardized Python server for integrating with multiple Electronic Health Record (EHR) systems. This server provides a unified API interface for interacting with various EHR providers including ElationHealth, AthenaHealth, and NextTech.

## Features

- **Multi-Provider Support**: Unified interface for multiple EHR systems
- **RESTful API**: Clean, well-documented REST endpoints
- **Async/Await**: Built with FastAPI for high performance
- **MongoDB Integration**: Persistent storage for connection configurations
- **Type Safety**: Full type hints and Pydantic validation
- **Error Handling**: Comprehensive error handling and logging
- **Health Checks**: Built-in health monitoring endpoints

## Supported EHR Providers

- **ElationHealth**: Full patient and appointment management
- **AthenaHealth**: Full patient and appointment management
- **NextTech**: Full patient and appointment management

## Installation

1. **Clone the repository** (if applicable)

2. **Create a virtual environment**:
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

3. **Install dependencies**:
```bash
pip install -r requirements.txt
```

4. **Create a `.env` file** in the `ehr-server` directory:
```env
# Environment
ENV=development
DEBUG=True

# Server
PORT=8000
HOST=0.0.0.0

# Database
MONGODB_URI=mongodb://localhost:27017/ehr-engine

# EHR Provider Configuration (optional - can be set per connection)
ELATION_API_BASE_URL=https://api.elationhealth.com
ELATION_CLIENT_ID=your_client_id
ELATION_CLIENT_SECRET=your_client_secret

ATHENA_API_BASE_URL=https://api.athenahealth.com
ATHENA_API_KEY=your_api_key
ATHENA_SECRET=your_secret
ATHENA_VERSION=v1

NEXTTECH_API_BASE_URL=https://api.nexttech.com
NEXTTECH_API_KEY=your_api_key
NEXTTECH_SECRET=your_secret

# CORS (optional)
CORS_ORIGINS=http://localhost:3000,http://localhost:5173
```

5. **Start MongoDB** (if running locally):
```bash
mongod
```

6. **Run the server**:
```bash
python main.py
```

Or using uvicorn directly:
```bash
uvicorn main:app --reload --host 0.0.0.0 --port 8000
```

## API Documentation

Once the server is running, you can access:
- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Health Check
- `GET /health` - Server health status
- `GET /api/health` - Server health status

### EHR Connections
- `POST /api/connections` - Create a new EHR connection
- `GET /api/connections` - List all connections
- `GET /api/connections/{connection_id}` - Get connection by ID

### Patients
- `POST /api/patients` - Create a new patient
- `GET /api/patients/{patient_id}` - Get patient by ID
- `GET /api/patients` - Search patients

### Appointments
- `POST /api/appointments` - Create a new appointment
- `GET /api/appointments/{appointment_id}` - Get appointment by ID
- `GET /api/appointments` - List appointments with filters
- `DELETE /api/appointments/{appointment_id}` - Cancel an appointment

## Usage Examples

### Creating an EHR Connection

```python
import requests

# Create ElationHealth connection
response = requests.post("http://localhost:8000/api/connections", json={
    "provider": "elation",
    "organization_id": "org_123",
    "credentials": {
        "client_id": "your_client_id",
        "client_secret": "your_client_secret",
        "api_base_url": "https://api.elationhealth.com"
    },
    "metadata": {
        "name": "Main Clinic Connection"
    }
})
```

### Creating a Patient

```python
response = requests.post(
    "http://localhost:8000/api/patients?organization_id=org_123",
    json={
        "first_name": "John",
        "last_name": "Doe",
        "date_of_birth": "1990-01-15",
        "gender": "M",
        "email": "john.doe@example.com",
        "phone": "+1234567890"
    }
)
```

### Creating an Appointment

```python
response = requests.post(
    "http://localhost:8000/api/appointments?organization_id=org_123",
    json={
        "patient_id": "patient_123",
        "provider_id": "provider_456",
        "appointment_date": "2024-12-20",
        "appointment_time": "10:00:00",
        "duration_minutes": 30,
        "appointment_type": "consultation",
        "reason": "Annual checkup"
    }
)
```

## Development

### Code Style

This project follows PEP 8 style guidelines. Use `black` for formatting:

```bash
black .
```

### Linting

Use `flake8` for linting:

```bash
flake8 .
```

### Type Checking

Use `mypy` for type checking:

```bash
mypy .
```

### Testing

Run tests with pytest:

```bash
pytest
```

## Architecture

### Provider Pattern

The server uses a provider pattern where each EHR system has its own client implementation that extends `BaseEHRClient`. This allows for:

- Easy addition of new EHR providers
- Consistent interface across all providers
- Provider-specific implementations where needed

### Service Layer

The `EHRService` class provides a high-level interface for EHR operations, handling:
- Connection management
- Client instantiation
- Error handling
- Data transformation

### Factory Pattern

The `EHRClientFactory` creates appropriate client instances based on provider type, ensuring type safety and proper initialization.

## Security Considerations

- Store EHR credentials securely (consider using environment variables or secret management)
- Implement proper authentication/authorization for API endpoints
- Use HTTPS in production
- Validate and sanitize all inputs
- Implement rate limiting for API endpoints
- Log all EHR operations for audit purposes

## Production Deployment

1. Set `ENV=production` and `DEBUG=False` in `.env`
2. Use a production-grade MongoDB instance (MongoDB Atlas recommended)
3. Configure proper CORS origins
4. Set up reverse proxy (nginx) with SSL/TLS
5. Use process manager (PM2, systemd) for running the server
6. Set up monitoring and logging
7. Implement proper backup strategies for MongoDB

## Contributing

When adding a new EHR provider:

1. Create a new client class in `services/ehr_providers/` extending `BaseEHRClient`
2. Implement all abstract methods
3. Add provider enum to `schemas/ehr_schemas.py`
4. Register provider in `services/ehr_providers/factory.py`
5. Add provider-specific configuration to `config/settings.py`
6. Update this README

## License

[Your License Here]

## Support

For issues and questions, please [create an issue](link-to-issues) or contact the development team.

