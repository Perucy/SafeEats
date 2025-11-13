# SafeEats 🥗

SafeEats is a full-stack web application that helps people with food allergies identify potential allergens in food products. It uses OCR (Optical Character Recognition) to extract text from food label images and analyzes ingredient lists to detect common allergens.

## 🌟 Features

- **Image Scanning**: Upload food label images for automatic text extraction
- **Text Analysis**: Manually enter ingredient lists for analysis
- **Allergen Detection**: Detects 14+ common allergens including:
  - Milk & Dairy products
  - Eggs
  - Fish & Shellfish
  - Tree Nuts & Peanuts
  - Wheat/Gluten
  - Soy & Sesame
  - And more...
- **Customizable Allergen Profiles**: Select only the allergens you care about
- **User-Friendly Interface**: Clean, modern web interface
- **Scan History**: Track your previous scans (when using user profiles)
- **High Accuracy**: OCR with confidence scoring
- **RESTful API**: Full-featured backend API

## 🏗️ Architecture

SafeEats is built as a full-stack application:

- **Backend**: FastAPI (Python)
  - OCR Service (pytesseract + OpenCV)
  - Allergen Detection Engine
  - SQLite Database
  - RESTful API

- **Frontend**: Modern Web UI
  - Vanilla JavaScript
  - Responsive CSS
  - File upload with drag & drop

- **Database**: SQLite
  - User profiles
  - Scan history
  - Allergen preferences

## 📋 Prerequisites

- Python 3.13+
- [uv](https://github.com/astral-sh/uv) package manager
- Tesseract OCR (for text extraction)

### Installing Tesseract OCR

**macOS:**
```sh
brew install tesseract
```

**Ubuntu/Debian:**
```sh
sudo apt-get install tesseract-ocr
```

**Windows:**
Download from: https://github.com/UB-Mannheim/tesseract/wiki

## 🚀 Quick Start

1. **Clone the repository:**
   ```sh
   git clone https://github.com/your-username/SafeEats.git
   cd SafeEats
   ```

2. **Install uv (if not already installed):**
   ```sh
   curl -LsSf https://astral.sh/uv/install.sh | sh
   ```

3. **Install dependencies:**
   ```sh
   uv sync
   ```

4. **Start the backend server:**
   ```sh
   ./start_backend.sh
   # Or manually:
   uv run uvicorn backend.main:app --reload
   ```

5. **Start the frontend (in a new terminal):**
   ```sh
   ./start_frontend.sh
   # Or manually:
   cd frontend && python3 -m http.server 3000
   ```

6. **Open your browser:**
   ```
   http://localhost:3000
   ```

## 📖 Usage

### Web Interface

1. **Select Your Allergens**: Choose which allergens you want to check for
2. **Upload Image or Enter Text**:
   - **Image Mode**: Upload a photo of a food label
   - **Text Mode**: Paste ingredient list directly
3. **View Results**: Get instant allergen detection with highlighted matches

### API Usage

The backend API runs on `http://localhost:8000`

**API Documentation**: http://localhost:8000/docs

**Example: Scan Image**
```bash
curl -X POST "http://localhost:8000/scan" \
  -F "file=@label.jpg" \
  -F "allergens=milk,eggs,peanuts"
```

**Example: Analyze Text**
```bash
curl -X POST "http://localhost:8000/scan/text?text=Contains%20milk%2C%20eggs%2C%20wheat"
```

**Example: Get Available Allergens**
```bash
curl http://localhost:8000/allergens
```

## 🗂️ Project Structure

```
SafeEats/
├── backend/
│   ├── __init__.py
│   ├── main.py              # FastAPI application
│   ├── allergen_detector.py # Allergen detection logic
│   ├── ocr_service.py       # OCR text extraction
│   ├── database.py          # Database configuration
│   ├── models.py            # SQLAlchemy models
│   └── schemas.py           # Pydantic schemas
├── frontend/
│   ├── index.html           # Main HTML page
│   ├── styles.css           # Styling
│   └── app.js               # Frontend logic
├── test_images/             # Sample test images
├── data/                    # SQLite database (auto-created)
├── main.py                  # Legacy CLI tool
├── pyproject.toml           # Python dependencies
├── start_backend.sh         # Backend startup script
├── start_frontend.sh        # Frontend startup script
├── run.sh                   # Setup script
└── README.md
```

## 🔧 API Endpoints

### Allergens
- `GET /allergens` - Get list of all available allergens

### Users
- `POST /users` - Create new user
- `GET /users/{user_id}` - Get user by ID
- `GET /users` - List all users
- `PUT /users/{user_id}` - Update user
- `DELETE /users/{user_id}` - Delete user

### Scanning
- `POST /scan` - Scan image for allergens
- `POST /scan/text` - Analyze text for allergens
- `GET /users/{user_id}/history` - Get user's scan history

### Health
- `GET /health` - Health check endpoint

## 🧪 Testing

Test images are provided in the `test_images/` directory.

**Test with CLI:**
```sh
uv run main.py
```

**Test with API:**
```sh
# Start backend first
./start_backend.sh

# In another terminal, test the API
curl -X POST "http://localhost:8000/scan" \
  -F "file=@test_images/img1.jpg"
```

## 🛡️ Allergen Database

SafeEats detects the following allergens:

- **Milk/Dairy**: milk, butter, cheese, whey, casein, lactose
- **Eggs**: egg, albumin, mayonnaise
- **Fish**: salmon, tuna, cod, anchovy
- **Shellfish**: crab, lobster, shrimp, oyster
- **Tree Nuts**: almond, cashew, walnut, pecan, hazelnut
- **Peanuts**: peanut, groundnut
- **Wheat/Gluten**: wheat, flour, gluten, semolina
- **Soy**: soy, soya, tofu, edamame
- **Sesame**: sesame, tahini
- **Sulfites**: sulfite, sulfur dioxide
- **Mustard**: mustard seed
- **Celery**: celery, celeriac
- **Lupin**: lupin flour
- **Molluscs**: squid, octopus

## 🤝 Contributing

Contributions are welcome! Here's how you can help:

1. Fork the repository
2. Create a feature branch (`git checkout -b feature/amazing-feature`)
3. Commit your changes (`git commit -m 'Add amazing feature'`)
4. Push to the branch (`git push origin feature/amazing-feature`)
5. Open a Pull Request

## 📝 License

This project is licensed under the Apache License 2.0 - see the [LICENSE](LICENSE) file for details.

## ⚠️ Disclaimer

SafeEats is a helpful tool, but it should not be the sole method for allergen detection. Always:
- Read product labels carefully
- Verify with manufacturers when in doubt
- Consult with healthcare professionals regarding allergies
- Use SafeEats as a supplementary tool, not a replacement for careful label reading

## 🙏 Acknowledgments

- Tesseract OCR for text extraction
- FastAPI for the backend framework
- All contributors and users of SafeEats

## 📧 Support

For issues, questions, or suggestions, please open an issue on GitHub.

---

Made with ❤️ for people with food allergies