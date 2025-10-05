from django.shortcuts import render
from django.http import JsonResponse, FileResponse
from django.views.decorators.csrf import csrf_exempt
from django.core.files.storage import FileSystemStorage
import pandas as pd
import json
import os
from .utils.data_cleaner import DataCleaner
from .utils.chart_generator import ChartGenerator

session_storage = {}

def index(request):
    '''Landing page'''
    return render(request, 'cleaner/index.html')

def app_page(request):
    '''Main application page'''
    return render(request, 'cleaner/app.html')

@csrf_exempt
def upload_file(request):
    if request.method == 'POST' and request.FILES.get('file'):
        uploaded_file = request.FILES['file']
        
        file_ext = uploaded_file.name.split('.')[-1].lower()
        if file_ext not in ['csv', 'xls', 'xlsx']:
            return JsonResponse({'status': 'error', 'message': 'Invalid file type'}, status=400)
        
        fs = FileSystemStorage()
        filename = fs.save(uploaded_file.name, uploaded_file)
        file_path = fs.path(filename)
        
        try:
            if file_ext == 'csv':
                df = pd.read_csv(file_path)
            else:
                df = pd.read_excel(file_path)
        except Exception as e:
            fs.delete(filename)
            return JsonResponse({'status': 'error', 'message': f'Error reading file: {str(e)}'}, status=400)
        
        session_id = str(hash(filename))
        
        session_storage[session_id] = {
            'original_df': df,
            'cleaned_df': None,
            'filename': filename,
            'file_path': file_path
        }
        
        cleaner = DataCleaner(df)
        column_types = cleaner.detect_column_types()
        
        preview = df.head(10).to_dict('records')
        
        return JsonResponse({
            'status': 'success',
            'session_id': session_id,
            'preview': preview,
            'columns': df.columns.tolist(),
            'column_types': column_types,
            'shape': {'rows': df.shape[0], 'columns': df.shape[1]}
        })
    
    return JsonResponse({'status': 'error', 'message': 'No file uploaded'}, status=400)

@csrf_exempt
def clean_data(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        session_id = data.get('session_id')
        
        if session_id not in session_storage:
            return JsonResponse({'status': 'error', 'message': 'Session not found'}, status=404)
        
        df = session_storage[session_id]['original_df'].copy()
        
        cleaner = DataCleaner(df)
        
        if data.get('remove_duplicates', True):
            cleaner.remove_duplicates(keep=data.get('duplicate_keep', 'first'))
        
        missing_config = {
            'drop_threshold': data.get('drop_threshold', 50),
            'numeric_strategy': data.get('numeric_strategy', 'mean'),
            'numeric_fill_value': data.get('numeric_fill_value'),
            'categorical_strategy': data.get('categorical_strategy', 'mode'),
            'categorical_fill_value': data.get('categorical_fill_value', 'Unknown')
        }
        cleaner.handle_missing_values(missing_config)
        
        if data.get('convert_datetime', True):
            cleaner.convert_datetime_columns(data.get('date_columns'))
        
        cleaned_df = cleaner.get_cleaned_dataframe()
        session_storage[session_id]['cleaned_df'] = cleaned_df
        
        summary = cleaner.get_statistical_summary()
        column_types = cleaner.detect_column_types()
        
        return JsonResponse({
            'status': 'success',
            'summary': summary,
            'column_types': column_types,
            'preview': cleaned_df.head(10).to_dict('records')
        })
    
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)

@csrf_exempt
def generate_charts(request):
    if request.method == 'POST':
        data = json.loads(request.body)
        session_id = data.get('session_id')
        
        if session_id not in session_storage:
            return JsonResponse({'status': 'error', 'message': 'Session not found'}, status=404)
        
        df = session_storage[session_id].get('cleaned_df')
        if df is None:
            df = session_storage[session_id]['original_df']
        
        chart_gen = ChartGenerator(df)
        
        chart_config = {
            'bar_cat_col': data.get('bar_cat_col'),
            'bar_num_col': data.get('bar_num_col'),
            'bar_agg_type': data.get('bar_agg_type', 'sum'),
            'bar_top_n': data.get('bar_top_n', 10),
            'line_date_col': data.get('line_date_col'),
            'line_num_col': data.get('line_num_col'),
            'line_freq': data.get('line_freq', 'D'),
            'hist_num_col': data.get('hist_num_col'),
            'hist_bins': data.get('hist_bins', 30),
            'pie_cat_col': data.get('pie_cat_col'),
            'pie_top_n': data.get('pie_top_n', 8)
        }
        
        charts = chart_gen.generate_all_charts(chart_config)
        
        cleaned_filename = f"cleaned_{session_storage[session_id]['filename']}"
        cleaned_path = os.path.join('media', cleaned_filename)
        df.to_csv(cleaned_path, index=False)
        
        return JsonResponse({
            'status': 'ok',
            'charts': charts,
            'download_clean_csv_url': f'/download/cleaned/{cleaned_filename}/'
        })
    
    return JsonResponse({'status': 'error', 'message': 'Invalid request'}, status=400)

def download_cleaned(request, filename):
    file_path = os.path.join('media', filename)
    if os.path.exists(file_path):
        return FileResponse(open(file_path, 'rb'), as_attachment=True, filename=filename)
    return JsonResponse({'status': 'error', 'message': 'File not found'}, status=404)