# Overview

This is a Flask-based web service that scrapes exchange rate data from the DOF (Diario Oficial de la Federación) website. The application validates date inputs and retrieves historical exchange rate information for specified dates. The service is designed to provide exchange rate data through a web API interface.

# User Preferences

Preferred communication style: Simple, everyday language.

# System Architecture

## Backend Framework
- **Flask**: Lightweight Python web framework chosen for its simplicity and ease of deployment
- **Single-file architecture**: Main application logic contained in `app.py` with a separate entry point in `main.py`
- **Request validation**: Custom date validation function to ensure data integrity before processing

## Web Scraping Architecture
- **BeautifulSoup**: HTML parsing library for extracting exchange rate data from DOF website
- **Requests library**: HTTP client for making web requests to external sites
- **Regular expressions**: Pattern matching for data extraction and validation

## Data Processing
- **Date handling**: Uses Python's datetime module for date validation and formatting
- **Input sanitization**: Comprehensive validation for day, month, and year parameters
- **Error handling**: Structured error responses with descriptive messages in Spanish

## Application Structure
- **Modular design**: Separation of concerns with dedicated functions for validation and scraping
- **Environment configuration**: Support for environment variables for configuration management
- **Logging**: Debug-level logging configured for troubleshooting and monitoring

## API Design
- **RESTful endpoints**: JSON-based API responses for exchange rate data
- **Error responses**: Standardized error handling with appropriate HTTP status codes
- **Date range validation**: Supports historical data from 1990 to 2030

# External Dependencies

## Web Scraping Target
- **DOF Website**: Official Mexican government publication site for exchange rates
- **HTML parsing**: Dependency on the structure of the DOF website remaining consistent

## Python Libraries
- **Flask**: Web framework for HTTP server functionality
- **BeautifulSoup4**: HTML/XML parsing for web scraping
- **Requests**: HTTP library for external web requests
- **Regular expressions (re)**: Built-in Python module for pattern matching

## Runtime Environment
- **Python runtime**: Requires Python environment with pip package management
- **Environment variables**: Uses SESSION_SECRET for Flask configuration
- **Network access**: Requires outbound HTTP access to scrape DOF website