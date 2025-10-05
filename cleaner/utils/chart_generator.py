import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import pandas as pd
import numpy as np
from io import BytesIO
import base64
from threading import Lock

matplotlib_lock = Lock()

class ChartGenerator:
    def __init__(self, df):
        self.df = df
    
    def _fig_to_base64(self, fig):
        buffer = BytesIO()
        fig.savefig(buffer, format='png', dpi=100, bbox_inches='tight')
        buffer.seek(0)
        image_base64 = base64.b64encode(buffer.read()).decode('utf-8')
        plt.close(fig)
        return f"data:image/png;base64,{image_base64}"
    
    def generate_bar_chart(self, cat_column, num_column, agg_type='sum', top_n=10):
        with matplotlib_lock:
            fig, ax = plt.subplots(figsize=(10, 6))
            
            if agg_type == 'count':
                data = self.df[cat_column].value_counts().head(top_n)
            else:
                grouped = self.df.groupby(cat_column)[num_column]
                if agg_type == 'mean':
                    data = grouped.mean().sort_values(ascending=False).head(top_n)
                elif agg_type == 'sum':
                    data = grouped.sum().sort_values(ascending=False).head(top_n)
                else:
                    data = grouped.median().sort_values(ascending=False).head(top_n)
            
            colors = plt.cm.viridis(np.linspace(0, 1, len(data)))
            ax.bar(range(len(data)), data.values, color=colors)
            ax.set_xticks(range(len(data)))
            ax.set_xticklabels(data.index, rotation=45, ha='right')
            ax.set_xlabel(cat_column, fontsize=12, fontweight='bold')
            ax.set_ylabel(f'{agg_type.capitalize()} of {num_column}' if agg_type != 'count' else 'Count', 
                         fontsize=12, fontweight='bold')
            ax.set_title(f'Top {top_n} {cat_column} by {agg_type.capitalize()}', 
                        fontsize=14, fontweight='bold', pad=20)
            ax.grid(axis='y', alpha=0.3)
            plt.tight_layout()
            
            return self._fig_to_base64(fig)
    
    def generate_line_chart(self, date_column, num_column, freq='D'):
        with matplotlib_lock:
            fig, ax = plt.subplots(figsize=(12, 6))
            
            df_sorted = self.df.sort_values(date_column)
            df_sorted[date_column] = pd.to_datetime(df_sorted[date_column])
            
            df_resampled = df_sorted.set_index(date_column)[num_column].resample(freq).mean()
            
            ax.plot(df_resampled.index, df_resampled.values, 
                   linewidth=2, color='#2563eb', marker='o', markersize=4)
            ax.fill_between(df_resampled.index, df_resampled.values, alpha=0.3, color='#2563eb')
            
            ax.set_xlabel(date_column, fontsize=12, fontweight='bold')
            ax.set_ylabel(num_column, fontsize=12, fontweight='bold')
            ax.set_title(f'{num_column} Over Time', fontsize=14, fontweight='bold', pad=20)
            ax.grid(True, alpha=0.3)
            plt.xticks(rotation=45, ha='right')
            plt.tight_layout()
            
            return self._fig_to_base64(fig)
    
    def generate_histogram(self, num_column, bins=30):
        with matplotlib_lock:
            fig, ax = plt.subplots(figsize=(10, 6))
            
            data = self.df[num_column].dropna()
            n, bins_edges, patches = ax.hist(data, bins=bins, color='#10b981', 
                                             alpha=0.7, edgecolor='black')
            
            cm = plt.cm.viridis
            bin_centers = 0.5 * (bins_edges[:-1] + bins_edges[1:])
            col = bin_centers - min(bin_centers)
            col /= max(col)
            for c, p in zip(col, patches):
                plt.setp(p, 'facecolor', cm(c))
            
            ax.set_xlabel(num_column, fontsize=12, fontweight='bold')
            ax.set_ylabel('Frequency', fontsize=12, fontweight='bold')
            ax.set_title(f'Distribution of {num_column}', fontsize=14, fontweight='bold', pad=20)
            ax.grid(axis='y', alpha=0.3)
            
            mean_val = data.mean()
            median_val = data.median()
            ax.axvline(mean_val, color='red', linestyle='--', linewidth=2, label=f'Mean: {mean_val:.2f}')
            ax.axvline(median_val, color='blue', linestyle='--', linewidth=2, label=f'Median: {median_val:.2f}')
            ax.legend()
            
            plt.tight_layout()
            
            return self._fig_to_base64(fig)
    
    def generate_pie_chart(self, cat_column, top_n=8):
        with matplotlib_lock:
            fig, ax = plt.subplots(figsize=(10, 8))
            
            value_counts = self.df[cat_column].value_counts()
            
            if len(value_counts) > top_n:
                top_values = value_counts.head(top_n)
                other_sum = value_counts[top_n:].sum()
                top_values['Other'] = other_sum
            else:
                top_values = value_counts
            
            colors = plt.cm.Set3(np.linspace(0, 1, len(top_values)))
            wedges, texts, autotexts = ax.pie(top_values.values, labels=top_values.index, 
                                               autopct='%1.1f%%', startangle=90, colors=colors,
                                               textprops={'fontsize': 10, 'fontweight': 'bold'})
            
            for autotext in autotexts:
                autotext.set_color('white')
                autotext.set_fontsize(9)
            
            ax.set_title(f'Distribution of {cat_column}', fontsize=14, fontweight='bold', pad=20)
            plt.tight_layout()
            
            return self._fig_to_base64(fig)
    
    def generate_all_charts(self, config):
        charts = {}
        
        try:
            if config.get('bar_cat_col') and config.get('bar_num_col'):
                charts['bar'] = self.generate_bar_chart(
                    config['bar_cat_col'],
                    config['bar_num_col'],
                    config.get('bar_agg_type', 'sum'),
                    config.get('bar_top_n', 10)
                )
        except Exception as e:
            charts['bar'] = None
        
        try:
            if config.get('line_date_col') and config.get('line_num_col'):
                charts['line'] = self.generate_line_chart(
                    config['line_date_col'],
                    config['line_num_col'],
                    config.get('line_freq', 'D')
                )
        except Exception as e:
            charts['line'] = None
        
        try:
            if config.get('hist_num_col'):
                charts['histogram'] = self.generate_histogram(
                    config['hist_num_col'],
                    config.get('hist_bins', 30)
                )
        except Exception as e:
            charts['histogram'] = None
        
        try:
            if config.get('pie_cat_col'):
                charts['pie'] = self.generate_pie_chart(
                    config['pie_cat_col'],
                    config.get('pie_top_n', 8)
                )
        except Exception as e:
            charts['pie'] = None
        
        return charts