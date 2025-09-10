# AI Triage Assistant

An intelligent AI-powered medical triage assistant that provides comprehensive symptom analysis, emergency recommendations, and healthcare guidance. Built with FastAPI backend and Next.js frontend.

## 🚀 Features

- **AI-Powered Symptom Analysis**: Advanced symptom extraction and analysis using OpenAI GPT models
- **Comprehensive Triage Reports**: Detailed medical assessments with priority levels and urgency scores
- **Location-Aware Healthcare**: Smart hospital and emergency contact suggestions based on user location
- **Interactive Web Interface**: Modern, responsive React/Next.js frontend with real-time analysis
- **Multiple Export Formats**: Download reports as PDF, TXT, or JSON
- **Emergency Guidance**: Immediate action recommendations and red flag identification
- **Home Remedies & Medications**: Safe, AI-curated treatment suggestions
- **Professional Medical Disclaimer**: Clear guidance on when to seek professional medical help

## 🏗️ Project Structure

```
AITriageAssistant/
├── api/                          # FastAPI backend
│   ├── src/
│   │   ├── handlers/            # API route handlers
│   │   │   ├── triage.py        # Basic triage endpoint
│   │   │   └── triage_report.py # Comprehensive report endpoint
│   │   └── main.py              # FastAPI application entry point
│   └── Makefile                 # Development commands
├── core/                        # Core business logic
│   ├── services/                # AI and processing services
│   │   ├── ai_processor.py      # OpenAI API integration
│   │   ├── location_services.py # Location-based healthcare lookup
│   │   ├── symptom_extractor.py # Symptom extraction logic
│   │   ├── simple_symptom_extractor.py # Simplified extraction
│   │   └── triage_report_generator.py # Comprehensive report generation
│   ├── config/                  # Configuration management
│   ├── database/                # Database utilities
│   └── security/                # Security utilities
├── frontend/                    # Next.js frontend application
│   ├── src/
│   │   ├── app/                 # Next.js app directory
│   │   │   ├── globals.css      # Global styles
│   │   │   ├── layout.tsx       # Root layout
│   │   │   └── page.tsx         # Home page
│   │   └── components/          # React components
│   │       ├── SymptomAnalyzer.tsx # Main analysis component
│   │       ├── SymptomForm.tsx     # Symptom input form
│   │       └── TriageReport.tsx    # Report display component
│   ├── package.json             # Frontend dependencies
│   └── tailwind.config.js       # Tailwind CSS configuration
├── shared/                      # Shared utilities and schemas
│   ├── models/                  # Data models
│   ├── schemas/                 # Pydantic schemas
│   │   ├── symptom.py           # Symptom data structures
│   │   ├── triage.py            # Triage data structures
│   │   ├── triage_report.py     # Report data structures
│   │   └── simple_symptom.py    # Simplified symptom schemas
│   └── utils/                   # Utility functions
├── .env.local                   # Environment variables (create from env.example)
├── env.example                  # Environment variables template
├── pyproject.toml               # Python project configuration
├── poetry.lock                  # Poetry dependency lock file
└── README.md                    # This file
```

## 🚀 Quick Start

### Prerequisites

- Python 3.11+
- Node.js 18+
- OpenAI API Key

### 1. Clone and Setup

```bash
git clone https://github.com/AbdulTres2200/AITriageAssistant.git
cd AITriageAssistant
```

### 2. Backend Setup

```bash
# Install Python dependencies
poetry install

# Set up environment variables
cp env.example .env.local
# Edit .env.local and add your OpenAI API key
```

### 3. Frontend Setup

```bash
cd frontend
npm install
```

### 4. Run the Application

**Terminal 1 - Backend:**
```bash
# From project root
poetry run python api/src/main.py
```

**Terminal 2 - Frontend:**
```bash
# From frontend directory
npm run dev
```

### 5. Access the Application

- **Frontend**: http://localhost:3000
- **Backend API**: http://localhost:8000
- **API Documentation**: http://localhost:8000/docs

## 🔧 Environment Configuration

Create `.env.local` with the following variables:

```bash
# OpenAI API Configuration
OPENAI_API_KEY=your_openai_api_key_here

# Development Settings
ENVIRONMENT=development

# API Configuration
API_BASE_URL=http://127.0.0.1:8000

# CORS Settings
CORS_ORIGINS=http://localhost:3000,http://127.0.0.1:3000
```

## 📡 API Endpoints

### Core Endpoints

- `POST /api/v1/triage/comprehensive-report` - Generate comprehensive triage report
- `POST /api/v1/triage/extract-symptoms` - Extract symptoms from text
- `GET /health` - Health check endpoint

### Request Format

```json
{
  "symptoms": "I have been experiencing severe chest pain for the last hour, along with shortness of breath and dizziness. I live in New York."
}
```

### Response Format

```json
{
  "case_id": "TRIAGE-1234567890",
  "timestamp": "2025-01-10T12:00:00Z",
  "original_symptoms": "I have been experiencing...",
  "extracted_symptoms": [...],
  "priority_level": "high",
  "urgency_score": 8,
  "estimated_severity": "critical",
  "potential_conditions": [...],
  "care_instructions": {...},
  "emergency_contacts": [...],
  "healthcare_facilities": [...],
  "home_remedies": [...],
  "medication_suggestions": [...],
  "red_flags": [...],
  "comfort_measures": [...],
  "prevention_tips": [...],
  "ai_confidence": 0.95,
  "processing_time_ms": 5000,
  "ai_model_used": "gpt-3.5-turbo-1106"
}
```

## 🎯 Key Features Explained

### AI-Powered Analysis
- **Symptom Extraction**: Automatically identifies and categorizes symptoms from natural language
- **Severity Assessment**: Rates symptom severity on a 1-5 scale
- **Condition Prediction**: Suggests potential medical conditions based on symptoms
- **Priority Triage**: Assigns urgency levels and priority scores

### Location-Aware Services
- **Smart Hospital Lookup**: Provides guidance for finding local healthcare facilities
- **Emergency Contacts**: Suggests location-appropriate emergency numbers
- **Geographic Context**: Considers user location for relevant healthcare information

### Comprehensive Reporting
- **Multi-Format Export**: PDF, TXT, and JSON download options
- **Collapsible Sections**: Organized, user-friendly report layout
- **Professional Styling**: Clean, medical-grade visual design
- **Responsive Design**: Works on desktop and mobile devices

## 🛠️ Development

### Code Quality Tools

```bash
# Python formatting and linting
poetry run black .
poetry run isort .
poetry run flake8 .
poetry run mypy .

# Frontend linting
cd frontend
npm run lint
npm run build
```

### Testing

```bash
# Backend tests
poetry run pytest

# Frontend tests
cd frontend
npm test
```

## 🔒 Security & Privacy

- **No Data Storage**: User inputs are processed in real-time and not stored
- **API Key Security**: OpenAI API keys are securely managed through environment variables
- **CORS Protection**: Configured for specific origins in development
- **Input Validation**: All inputs are validated using Pydantic schemas

## ⚠️ Medical Disclaimer

**IMPORTANT**: This application is for informational purposes only and should not replace professional medical advice, diagnosis, or treatment. Always seek the advice of qualified healthcare providers with questions about medical conditions.

- For medical emergencies, call emergency services immediately
- This tool provides general guidance and should not be used for life-threatening situations
- Always consult with healthcare professionals for proper medical evaluation

## 🤝 Contributing

We welcome contributions! Here's how you can help:

1. **Fork the repository** on GitHub
2. **Clone your fork** locally:
   ```bash
   git clone https://github.com/AbdulTres2200/AITriageAssistant.git
   cd AITriageAssistant
   ```
3. **Create a feature branch**:
   ```bash
   git checkout -b feature/amazing-feature
   ```
4. **Make your changes** and test them thoroughly
5. **Commit your changes**:
   ```bash
   git commit -m 'Add amazing feature'
   ```
6. **Push to your fork**:
   ```bash
   git push origin feature/amazing-feature
   ```
7. **Open a Pull Request** on GitHub

### Development Guidelines

- Follow the existing code style and structure
- Add tests for new features
- Update documentation as needed
- Ensure all tests pass before submitting
- Use meaningful commit messages

### Areas for Contribution

- 🏥 **Medical accuracy improvements**
- 🌍 **Location services expansion**
- 🎨 **UI/UX enhancements**
- 🧪 **Testing and quality assurance**
- 📚 **Documentation improvements**
- 🚀 **Performance optimizations**

## 📊 Project Status

[![GitHub stars](https://img.shields.io/github/stars/AbdulTres2200/AITriageAssistant?style=social)](https://github.com/AbdulTres2200/AITriageAssistant)
[![GitHub forks](https://img.shields.io/github/forks/AbdulTres2200/AITriageAssistant?style=social)](https://github.com/AbdulTres2200/AITriageAssistant)
[![GitHub issues](https://img.shields.io/github/issues/AbdulTres2200/AITriageAssistant)](https://github.com/AbdulTres2200/AITriageAssistant/issues)
[![GitHub pull requests](https://img.shields.io/github/issues-pr/AbdulTres2200/AITriageAssistant)](https://github.com/AbdulTres2200/AITriageAssistant/pulls)

## 📄 License

This project is licensed under the MIT License - see the [LICENSE](LICENSE) file for details.

## ⭐ Star This Repository

If you find this project helpful, please give it a star on GitHub! It helps others discover the project and shows your support.

## 🙏 Acknowledgments

- OpenAI for providing the GPT models that power the AI analysis
- FastAPI for the excellent Python web framework
- Next.js and React for the modern frontend framework
- The medical community for guidance on triage best practices

---

**Built with ❤️ for better healthcare accessibility**