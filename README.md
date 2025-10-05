# Data Cleaning & Visualization Web Application

A professional Django-based web application for automated data cleaning and simultaneous multi-chart visualization generation.

## Features

- **File Upload**: Support for CSV, XLS, and XLSX files (up to 10MB)
- **Automated Data Cleaning**:
  - Duplicate row detection and removal
  - Intelligent missing value handling (mean/median/mode imputation)
  - Automatic column type detection (numeric, datetime, categorical)
  - Datetime conversion for date columns
- **Statistical Summary**: Comprehensive statistics for all columns
- **4 Simultaneous Visualizations**:
  - Bar Chart: Category analysis with aggregation
  - Line Chart: Time-series trends
  - Histogram: Distribution analysis
  - Pie Chart: Category proportions
- **Modern UI**: Responsive Tailwind CSS design
- **Export Options**: Download cleaned CSV and statistical summaries

## Tech Stack

- **Backend**: Django 4.2.7
- **Data Processing**: Pandas, NumPy
- **Visualization**: Matplotlib (server-side rendering)
- **Frontend**: Tailwind CSS
- **File Handling**: openpyxl for Excel files

## Installation

### 1. Clone the repository
```bash
git clone <your-repo-url>
cd data_viz_project
```

### 2. Create virtual environment
```bash
python -m venv venv
source venv/bin/activate  # On Windows: venv\\Scripts\\activate
```

### 3. Install dependencies
```bash
pip install -r requirements.txt
```

### 4. Run migrations
```bash
python manage.py migrate
```

### 5. Create media directory
```bash
mkdir media
```

### 6. Run development server
```bash
python manage.py runserver
```

### 7. Access the application
Open your browser and navigate to: `http://127.0.0.1:8000/`

## Usage Guide

### Step 1: Upload Dataset
- Click the upload area or drag and drop your CSV/Excel file
- Maximum file size: 10MB
- Supported formats: CSV, XLS, XLSX

### Step 2: Configure Cleaning Options
- **Duplicates**: Choose to remove duplicates and which occurrence to keep
- **Missing Values**: Set threshold for column dropping
- Choose imputation strategy for numeric columns (mean/median/mode)
- Choose strategy for categorical columns (mode/custom value)

### Step 3: Clean Data
- Click "Clean Data" button
- View statistical summary and cleaned preview
- Download cleaned CSV if needed

### Step 4: Generate Visualizations
- Select columns for each chart type:
  - **Bar Chart**: Category column + numeric column + aggregation type
  - **Line Chart**: Date column + numeric column + frequency
  - **Histogram**: Numeric column + number of bins
  - **Pie Chart**: Category column + top N categories
- Click "Generate All Charts" button
- All 4 charts are generated simultaneously and displayed in a grid

### Step 5: Export Results
- Download cleaned CSV file
- Download statistical summary (JSON)
- Save individual chart images (right-click on charts)

## Project Structure

```
data_viz_project/
├── manage.py
├── requirements.txt
├── README.md
├── data_viz_project/
│   ├── __init__.py
│   ├── settings.py
│   ├── urls.py
│   └── wsgi.py
└── cleaner/
    ├── __init__.py
    ├── admin.py
    ├── apps.py
    ├── models.py
    ├── views.py
    ├── urls.py
    ├── utils/
    │   ├── __init__.py
    │   ├── data_cleaner.py
    │   └── chart_generator.py
    ├── tests/
    │   ├── __init__.py
    │   └── test_data_cleaner.py
    └── templates/
        └── cleaner/
            └── index.html
```

## API Endpoints

- `POST /upload/` - Upload and validate file
- `POST /clean/` - Clean data with specified configuration
- `POST /generate-charts/` - Generate all 4 charts simultaneously
- `GET /download/cleaned/<filename>/` - Download cleaned CSV
- `GET /download/summary/<filename>/` - Download statistical summary

## Testing

Run unit tests:
```bash
python manage.py test cleaner
```

Or run specific test file:
```bash
python -m unittest cleaner.tests.test_data_cleaner
```

## Configuration

### File Upload Limits
Edit in `settings.py`:
```python
FILE_UPLOAD_MAX_MEMORY_SIZE = 10485760  # 10MB
DATA_UPLOAD_MAX_MEMORY_SIZE = 10485760
```

### Chart Settings
Modify chart parameters in `chart_generator.py`:
- Figure sizes (figsize parameter)
- Color schemes (plt.cm colors)
- DPI settings
- Chart styles

## Performance Considerations

- **Large Files**: For datasets >100k rows, consider implementing pagination
- **Memory**: Monitor memory usage for large files
- **Caching**: Implement Redis caching for production (optional)
- **Async Processing**: Use Celery for heavy computations (optional)

## Production Deployment

1. Set `DEBUG = False` in settings.py
2. Configure `ALLOWED_HOSTS`
3. Set a strong `SECRET_KEY`
4. Use a production database (PostgreSQL)
5. Configure static files serving
6. Set up HTTPS
7. Implement rate limiting
8. Add authentication if needed

## Troubleshooting

### Charts not displaying
- Check that Matplotlib backend is set to 'Agg'
- Verify matplotlib_lock is being used correctly
- Check browser console for errors

### File upload fails
- Verify file size is under 10MB
- Check file permissions on media directory
- Ensure correct file format (CSV/XLS/XLSX)

### Memory errors
- Reduce file size
- Increase system memory
- Implement chunked file reading

## Contributing

1. Fork the repository
2. Create a feature branch
3. Make your changes
4. Add tests
5. Submit a pull request

## License

MIT License - feel free to use this project for personal or commercial purposes.

## Support

For issues and questions:
- Open an issue on GitHub
- Check existing documentation
- Review test cases for examples

## Future Enhancements

- [ ] Add more chart types (scatter, box plots, heatmaps)
- [ ] Implement user authentication
- [ ] Add data export to multiple formats
- [ ] Support for larger datasets with streaming
- [ ] Real-time collaboration features
- [ ] Advanced filtering and data transformation
- [ ] Machine learning insights
- [ ] API for programmatic access
"""

# Save the HTML template to file
# The HTML content is already included above in the main code section