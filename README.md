
# M&M OneCore Services – Multi-Agent AI Business Platform

## Project Overview

M&M OneCore Services – Multi-Agent AI Business Platform is an AI-powered business management system developed for a moving and home services company. The platform automates the complete customer service lifecycle, from booking requests to business analytics, using a coordinated multi-agent architecture built with Google's Agent Development Kit (ADK).

The system consists of six specialized AI agents responsible for customer intake, quotation generation, customer support, operations management, billing, and business intelligence. Rather than relying on a single general-purpose assistant, each agent focuses on a specific business function while sharing information through a centralized SQLite database, enabling accurate, consistent, and efficient workflow automation.

The project demonstrates how AI agents can collaborate to streamline real-world business operations by reducing manual administrative work, improving operational efficiency, and providing actionable business insights through automated analytics and reporting.


## Business Problem

M&M OneCore Services manages a variety of home and moving services, including moving, furniture assembly, kitchen installation, plumbing, electrical work, painting, and cleaning. Traditionally, handling customer requests requires multiple manual steps such as collecting booking information, preparing quotations, answering customer inquiries, assigning workers and vehicles, generating invoices, tracking payments, and monitoring business performance.

As the number of bookings grows, these manual processes become increasingly time-consuming and prone to delays, inconsistent information, and administrative overhead. Business owners often need to switch between spreadsheets, messaging applications, and paper-based records to manage daily operations, making it difficult to maintain an efficient workflow and gain real-time visibility into business performance.

This project addresses these challenges by introducing a coordinated multi-agent AI platform that automates the complete business workflow while maintaining a single source of truth through a shared database.


## Solution Overview

To address these operational challenges, this project implements a multi-agent AI platform in which each agent is responsible for a specific business function. Instead of relying on a single AI assistant to perform every task, the platform divides responsibilities among specialized agents that collaborate through a shared SQLite database.

The platform currently consists of six AI agents:

* **Customer Intake Agent** – Collects customer booking information and creates new service requests.
* **Quotation Agent** – Reviews booking details and prepares professional quotation summaries with service recommendations.
* **Customer Support Agent** – Allows customers to update booking information, contact details, and special requirements after a booking has been created.
* **Operations Agent** – Manages day-to-day operations by assigning workers and vehicles, updating booking statuses, and tracking operational checklists.
* **Billing Agent** – Generates professional invoices, calculates pricing, VAT, and payment status, and maintains invoice records.
* **Business Intelligence & Analytics Agent** – Provides business insights, key performance indicators (KPIs), revenue analytics, operational metrics, and data-driven recommendations through read-only analysis.

By separating responsibilities across specialized agents, the platform becomes easier to maintain, extend, and scale while ensuring that each business process is handled consistently and efficiently.


## Key Features

* Multi-agent AI architecture built with Google Agent Development Kit (ADK).
* Six specialized AI agents collaborating through a shared SQLite database.
* Automated customer booking and service request management.
* Intelligent quotation generation with service recommendations.
* Customer self-service support for updating bookings and contact information.
* Operations management with worker assignment, vehicle allocation, and operational checklists.
* Automated invoice generation with pricing calculations, VAT, and payment tracking.
* Business Intelligence & Analytics with KPIs, revenue insights, operational metrics, and business recommendations.
* Comprehensive unit and integration testing to ensure system reliability.
* Modular architecture designed for future expansion and additional AI agents.


## AI Multi-Agent Architecture

The platform is designed as a collaborative multi-agent system where each AI agent is responsible for a dedicated business function. Rather than assigning all responsibilities to a single AI assistant, specialized agents work together through a shared SQLite database, allowing each agent to focus on its own domain while maintaining a consistent view of business data.

| Agent                                   | Primary Responsibility                                                                                                    |
| --------------------------------------- | ------------------------------------------------------------------------------------------------------------------------- |
| Customer Intake Agent                   | Collects customer information and creates new bookings.                                                                   |
| Quotation Agent                         | Reviews booking details and prepares quotation summaries with service recommendations.                                    |
| Customer Support Agent                  | Updates customer information, booking details, and special requests after booking creation.                               |
| Operations Agent                        | Assigns workers and vehicles, manages booking statuses, and tracks operational checklists.                                |
| Billing Agent                           | Generates invoices, calculates pricing, VAT, and manages payment status.                                                  |
| Business Intelligence & Analytics Agent | Provides business insights, KPIs, revenue analysis, operational metrics, and recommendations through read-only analytics. |

All agents share a centralized SQLite database, enabling seamless communication while maintaining clear separation of responsibilities between business functions.


## Workflow

The platform follows a complete business workflow in which each AI agent performs a dedicated task before handing control to the next stage of the process.

```text
Customer
    │
    ▼
Customer Intake Agent
    │
    ▼
Quotation Agent
    │
    ▼
Customer Support Agent
    │
    ▼
Operations Agent
    │
    ▼
Billing Agent
    │
    ▼
Business Intelligence & Analytics Agent
```

Each stage updates a shared SQLite database, ensuring that every agent works with the latest business information while maintaining clear separation of responsibilities.

## System Architecture

### Figure 1. Version 1 (MVP) Architecture

![Version 1 Architecture](images/architecture_v1.png)

The Version 1 (MVP) architecture illustrates the complete implementation delivered in the current release. It consists of six AI agents built using Google ADK and powered by Google Gemini through Vertex AI, coordinated through a shared SQLite database to automate the end-to-end business workflow for M&M OneCore Services.

---

### Figure 2. Target Platform Architecture (Version 2+)

![Target Platform Architecture](images/architecture_v2.png)

The Target Platform Architecture presents the long-term vision for the M&M OneCore AI Platform. Future versions are planned to extend the MVP with external integrations, cloud infrastructure, customer communication channels, payment processing, dashboards, mobile applications, and additional business automation capabilities.


## Technology Stack

| Category                 | Technologies                                 |
| ------------------------ | -------------------------------------------- |
| **Programming Language** | Python 3                                     |
| **AI Framework**         | Google Agent Development Kit (ADK)           |
| **LLM**                  | Google Gemini (via Vertex AI)                |
| **Database**             | SQLite                                       |
| **Backend**              | Python, JSON                                 |
| **Testing**              | Pytest (Unit & Integration Testing)          |
| **Development Tools**    | Agents CLI, uv, Git, GitHub, Antigravity IDE |
| **Documentation**        | Markdown                                     |


   
# Project Structure

```text
mm-onecore-ai-platform/
│
├── app/                          # Main application
│   ├── agent.py                  # Customer Intake Agent
│   ├── tools.py                  # Shared business logic and database operations
│   ├── validation.py             # Input validation
│   ├── fast_api_app.py           # FastAPI application
│   └── app_utils/                # Shared utility modules
│       ├── telemetry.py
│       └── typing.py
│
├── analytics_app/                # Business Intelligence & Analytics Agent
├── billing_app/                  # Billing & Invoice Agent
├── operations_app/               # Operations Management Agent
├── quotation_app/                # Quotation Generation Agent
├── support_app/                  # Customer Support Agent
│
├── tests/                        # Unit, Integration and Evaluation tests
│
├── images/                       # Architecture diagrams
│
├── bookings.db                   # SQLite database
├── pricing.json                  # Pricing configuration
├── README.md                     # Project documentation
├── DEVELOPMENT.md                # Development guide
├── Dockerfile                    # Docker configuration
├── pyproject.toml                # Project dependencies
├── agents-cli-manifest.yaml      # Google ADK configuration
└── uv.lock                       # Dependency lock file
```


## Requirements

Before running the project, ensure the following software is installed:

* **Python 3.11 or later**
* **uv** – Python package and dependency manager
* **Google Agents CLI** – Used to develop, test, and run Google ADK agents
* **Google Cloud SDK** – Required for Vertex AI authentication and deployment
* **Git** – Version control
* *(Optional)* **Docker** – For containerized deployment



## Installation

Clone the repository:

```bash
git clone <repository-url>
cd mm-onecore-ai-platform
```

Install the project dependencies:

```bash
agents-cli install
```

Create a `.env` file in the project root with the following configuration:

```env
GOOGLE_GENAI_USE_VERTEXAI=True
GOOGLE_CLOUD_PROJECT=your-google-cloud-project-id
GOOGLE_CLOUD_LOCATION=global
```

Authenticate with Google Cloud using Application Default Credentials (ADC):

```bash
gcloud auth application-default login
```

Launch the local development environment:

```bash
agents-cli playground
```


## Quick Start

After completing the installation and authentication steps, launch the local development playground:

```bash
agents-cli playground
```

The playground provides an interactive environment where you can test each AI agent, simulate customer conversations, and validate the complete business workflow before deployment.



## Testing

This project includes comprehensive automated testing to ensure the reliability of the multi-agent platform.

Run all unit and integration tests using:

```bash
uv run pytest tests/unit tests/integration
```

Run code quality checks:

```bash
agents-cli lint
```

All tests were successfully passing during the final Version 1 release.


## Useful Commands

| Command                                      | Purpose                                  |
| -------------------------------------------- | ---------------------------------------- |
| `agents-cli install`                         | Install the project dependencies.        |
| `agents-cli playground`                      | Launch the local development playground. |
| `agents-cli lint`                            | Run code quality checks.                 |
| `uv run pytest tests/unit tests/integration` | Run all unit and integration tests.      |
| `agents-cli deploy`                          | Deploy the application to Google Cloud.  |



## Project Highlights

* Multi-agent AI platform built using Google Agent Development Kit (ADK).
* Six specialized AI agents collaborating through a shared SQLite database.
* End-to-end business workflow covering customer intake, quotation generation, customer support, operations, billing, and analytics.
* Dynamic operational checklist management with automated workflow updates.
* Automated invoice generation with pricing calculations, VAT, and payment tracking.
* Business Intelligence dashboard providing KPIs, revenue analytics, operational insights, and recommendations.
* Read-only analytics architecture to protect operational business data.
* Comprehensive unit and integration testing to ensure platform reliability.
* Modular architecture designed for future expansion and additional AI agents.



## Future Enhancements (Version 2)

The current release represents the Minimum Viable Product (MVP) of the M&M OneCore Services AI platform. Planned future enhancements include:

* Customer web and mobile application.
* Business owner dashboard with real-time analytics and operational monitoring.
* Google Maps integration for route planning and distance calculations.
* Email and SMS notifications for quotations, bookings, and invoices.
* Customer authentication and account management.
* Online payment integration.
* MCP (Model Context Protocol) server integration for external business tools and services.
* Calendar scheduling and workforce availability management.
* Multi-language support with expanded localization.
* Advanced reporting and business forecasting.


## License

This project was developed as part of the Google Kaggle AI Agents Intensive Course Capstone Project and is intended for educational and portfolio purposes.

Please contact the project author before reusing or redistributing substantial portions of this work.


## Acknowledgements

This project was developed as part of the **Google Kaggle AI Agents Intensive Course**.

Special thanks to the teams behind:

* Google Agent Development Kit (ADK)
* Google Gemini
* Google Cloud Platform
* Kaggle

Their tools and learning resources made the development of this project possible.























