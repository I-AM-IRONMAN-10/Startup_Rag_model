# SAN ACI Internal Policy RAG Platform

SAN ACI Internal Policy RAG Platform is a secure internal AI assistant created to help employees access company-approved policies, regulations, and internal documentation more efficiently.

This project was built with the main focus on designing and implementing the core RAG (Retrieval-Augmented Generation) system independently, including document ingestion, chunking, embedding generation, vector storage, and retrieval logic. AI assistance was mainly used to speed up application-level development such as frontend design, backend structuring, deployment workflows, and security integration.

The result is a practical internal company policy chatbot that combines custom-built retrieval intelligence with scalable application infrastructure.

---

## Project Objective

The main goal of this platform is to:

- Process SAN ACI internal policy documents
- Build a searchable policy knowledge base
- Retrieve relevant policies securely
- Use Groq API for final policy-based responses
- Enforce role-based permissions
- Prevent hallucinations
- Protect confidential internal information
- Provide admin controls for deployment and maintenance

---

## Personal Development Approach

### Custom-Built RAG System
The following parts were personally designed and structured as the core technical implementation:

- Document ingestion pipeline
- Policy text parsing
- Metadata extraction
- Intelligent chunking
- Embedding workflow
- ChromaDB vector storage
- Retrieval pipelines
- Access-level filtering

### AI-Assisted Application Development
AI tools were used mainly for:

- FastAPI backend structuring
- Next.js frontend scaffolding
- Authentication system setup
- Admin dashboard components
- Deployment planning
- Docker setup
- Security enhancement ideas
- Groq API integration support

This approach allowed stronger ownership of the retrieval system while accelerating surrounding production infrastructure.

---

## Key Features

### Document Processing
- Loads SAN_ACI_Rules_and_Regulations documentation
- Parses policy manuals and text files
- Cleans extracted text
- Preserves:
  - Policy title
  - Sections
  - Version
  - Effective date
  - Department
  - Access level
- Splits documents into optimized chunks
- Generates embeddings
- Stores vectors in ChromaDB

---

### Secure Policy Retrieval
- Retrieves only relevant approved policy sections
- Uses metadata filtering
- Enforces role restrictions
- Prevents unauthorized document exposure

---

### Groq-Powered Policy Generation
- Uses Groq API for final answer generation
- Answers only from retrieved documentation
- Includes policy citations
- Prevents hallucinations
- Blocks prompt injection attempts
- Refuses unsupported requests

---

### Role-Based Access Control
Supported roles:

- Employee
- Manager
- HR
- Finance
- Legal
- Executive
- CEO/Admin

---

### Admin Dashboard
- Upload policy files
- Re-index knowledge base
- Manage roles
- Configure Groq API keys
- Monitor system logs
- Audit usage
- Compliance oversight

---

## Tech Stack

### Core RAG
- Python
- ChromaDB
- LangChain / retrieval pipelines
- Embedding models
- Manual retrieval architecture

### Backend
- FastAPI
- JWT Authentication
- SQLite
- RBAC

### Frontend
- Next.js
- React
- Tailwind CSS

### AI Layer
- Groq API

### Deployment
- uv
- Docker
- GitHub

---

## Local Setup (Mac M2)

### Requirements
- Python 3.10+
- Node.js 18+
- uv package manager
- Groq API key

Install uv:
```bash
curl -LsSf https://astral.sh/uv/install.sh | sh