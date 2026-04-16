# Library Intelligence & Resource Optimization System (LIROS)

## 📌 Project Overview
LIROS is an advanced library management system designed to optimize academic resource distribution. It has been transformed from a standard book tracker into a research-driven platform that analyzes student demand patterns and provides semantic recommendations to maximize book turnover.

## 🚀 Core Features
- **Multi-Copy Tracking**: Supports tracking of multiple physical copies (4 copies per title) with automated availability updates.
- **Automated Waitlist**: Integrated waitlist management with SMTP email notifications triggered upon book returns.
- **Dynamic Inventory**: Live status tracking for every book in the collection.
- **Admin Command Center**: Secure dashboard for inventory oversight and waitlist management.

## 🔬 Research-Based Innovations
This project serves as a practical implementation for research into **Library Information Science** and **Operational Efficiency**:

### 1. Academic Demand Taxonomy
Every book in the 1000+ title dataset is classified into distinct academic domains, allowing for granular analysis of resource usage:
- Computer Science
- AI & Data Science
- Programming
- Infrastructure
- Systems
- Data Management

### 2. Semantic Recommendation Engine
To combat "information blocking" when a book is out of stock, LIROS implements a category-based recommendation system. It suggests up to 3 available similar books, facilitating research into student substitution behavior and satisfaction levels.

### 3. Predictive Demand Metrics (`request_count`)
The system logs every interaction with a book title, creating a dataset of `request_count`. This enables researchers to identify trending academic topics and predict future resource requirements.

### 4. Research Analytics Dashboard
The Admin Panel features a real-time analytics suite:
- **🔥 Trending Resources**: Ranking of books with the highest student interest.
- **📊 Demand Distribution**: A visual breakdown of interest across different academic categories using progress-stacked analytics.

## 🛠️ Tech Stack
- **Backend**: Python / Flask
- **Data Management**: CSV (Flat-file architecture for research portability)
- **Frontend**: Bootstrap 5 / FontAwesome
- **Notifications**: SMTP Integration

## ⚙️ Setup & Installation
1. **Clone the Project**:
   ```bash
   git clone <repository-url>
   cd library_book_notifier
   ```

2. **Install Dependencies**:
   ```bash
   pip install -r requirements.txt
   ```

3. **Configure Email**:
   Update your SMTP settings in `send_email.py` to enable notifications.

4. **Run the Server**:
   ```bash
   python app.py
   ```
   Access the system at `http://127.0.0.1:5000`

---
*This repository is maintained for the study: "Optimizing Academic Resource Allocation through Predictive Demand Analytics and Semantic Similarity."*
