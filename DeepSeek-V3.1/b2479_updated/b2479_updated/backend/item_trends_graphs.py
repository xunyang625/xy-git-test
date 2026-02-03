# backend/item_trends_graphs.py
import plotly.graph_objects as go
from plotly.subplots import make_subplots
import plotly.io as pio
import json
import os
import glob
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from backend.item_prices import OSRSItemPrices

class ItemTrendsGraphs:
    """Class to generate price trend graphs using Plotly"""
    
    def __init__(self):
        self.graphs_dir = "backend/item_trends_graphs"
        self.data_dir = "backend/item_prices_data"
        os.makedirs(self.graphs_dir, exist_ok=True)
        os.makedirs(self.data_dir, exist_ok=True)
        
        # Set Plotly template
        pio.templates.default = "plotly_white"
    
    def load_timeseries_data(self, item_id: int) -> Optional[Dict[str, Any]]:
        """Load timeseries data for a specific item"""
        try:
            # Look for the most recent timeseries file for this item
            pattern = os.path.join(self.data_dir, f"timeseries_{item_id}_*.json")
            files = glob.glob(pattern)
            
            if not files:
                # If no file exists, fetch new data
                prices = OSRSItemPrices()
                timeseries_data = prices.get_item_timeseries(item_id)
                if timeseries_data:
                    prices.save_timeseries_to_json(item_id, timeseries_data)
                return timeseries_data
            
            # Get the most recent file
            latest_file = max(files, key=os.path.getctime)
            
            with open(latest_file, 'r') as json_file:
                data = json.load(json_file)
            
            return data
            
        except Exception as e:
            print(f"Error loading timeseries data for item {item_id}: {e}")
            return None
    
    def load_item_mapping(self) -> Optional[Dict[int, Dict]]:
        """Load item ID to name mapping"""
        try:
            prices = OSRSItemPrices()
            return prices.get_item_mapping()
        except Exception as e:
            print(f"Error loading item mapping: {e}")
            return None
    
    def create_price_trend_graph(self, item_id: int, days_back: int = 30) -> Optional[str]:
        """Create a price trend graph for a specific item"""
        try:
            # Load data
            timeseries_data = self.load_timeseries_data(item_id)
            item_mapping = self.load_item_mapping()
            
            if not timeseries_data or 'data' not in timeseries_data:
                print(f"No data available for item {item_id}")
                return None
            
            # Get item name
            item_info = item_mapping.get(item_id, {}) if item_mapping else {}
            item_name = item_info.get('name', f"Item {item_id}")
            
            # Process data
            timestamps = []
            high_prices = []
            low_prices = []
            avg_prices = []
            
            for entry in timeseries_data['data']:
                timestamp = datetime.fromtimestamp(entry['timestamp'])
                
                # Filter by date range
                if days_back > 0:
                    cutoff_date = datetime.now() - timedelta(days=days_back)
                    if timestamp < cutoff_date:
                        continue
                
                timestamps.append(timestamp)
                high_prices.append(entry.get('avgHighPrice', 0))
                low_prices.append(entry.get('avgLowPrice', 0))
                
                # Calculate average price
                high = entry.get('avgHighPrice', 0)
                low = entry.get('avgLowPrice', 0)
                avg_prices.append((high + low) / 2 if high and low else 0)
            
            if not timestamps:
                print(f"No data within the specified range for item {item_id}")
                return None
            
            # Create the graph
            fig = make_subplots(
                rows=2, cols=1,
                subplot_titles=(
                    f'{item_name} - Price Trends',
                    f'{item_name} - Price Distribution'
                ),
                vertical_spacing=0.1,
                row_heights=[0.7, 0.3]
            )
            
            # Price trend line chart
            fig.add_trace(
                go.Scatter(
                    x=timestamps, y=high_prices,
                    name='High Price',
                    line=dict(color='green', width=2),
                    mode='lines'
                ),
                row=1, col=1
            )
            
            fig.add_trace(
                go.Scatter(
                    x=timestamps, y=low_prices,
                    name='Low Price',
                    line=dict(color='red', width=2),
                    mode='lines'
                ),
                row=1, col=1
            )
            
            fig.add_trace(
                go.Scatter(
                    x=timestamps, y=avg_prices,
                    name='Average Price',
                    line=dict(color='blue', width=2, dash='dash'),
                    mode='lines'
                ),
                row=1, col=1
            )
            
            # Price distribution histogram
            valid_prices = [p for p in avg_prices if p > 0]
            if valid_prices:
                fig.add_trace(
                    go.Histogram(
                        x=valid_prices,
                        name='Price Distribution',
                        marker_color='lightblue',
                        nbinsx=20
                    ),
                    row=2, col=1
                )
            
            # Update layout
            fig.update_layout(
                title_text=f"{item_name} - Price Analysis ({days_back} days)",
                height=800,
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            
            # Update axes
            fig.update_xaxes(title_text="Date", row=1, col=1)
            fig.update_yaxes(title_text="Price (GP)", row=1, col=1)
            fig.update_xaxes(title_text="Price Range", row=2, col=1)
            fig.update_yaxes(title_text="Frequency", row=2, col=1)
            
            # Format y-axis with commas for thousands
            fig.update_yaxes(tickformat=",", row=1, col=1)
            fig.update_xaxes(tickformat=",", row=2, col=1)
            
            # Save the graph
            filename = f"trend_{item_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            filepath = os.path.join(self.graphs_dir, filename)
            
            # Save as HTML (interactive)
            pio.write_html(fig, filepath)
            
            # Also save as static image
            image_filename = f"trend_{item_id}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.png"
            image_filepath = os.path.join(self.graphs_dir, image_filename)
            pio.write_image(fig, image_filepath, width=1200, height=800)
            
            print(f"Graphs saved for {item_name}:")
            print(f"  - Interactive: {filepath}")
            print(f"  - Static image: {image_filepath}")
            
            return filepath
            
        except Exception as e:
            print(f"Error creating graph for item {item_id}: {e}")
            return None
    
    def create_comparison_graph(self, item_ids: List[int], days_back: int = 30) -> Optional[str]:
        """Create a comparison graph for multiple items"""
        try:
            item_mapping = self.load_item_mapping()
            
            # Create figure
            fig = go.Figure()
            
            for item_id in item_ids:
                timeseries_data = self.load_timeseries_data(item_id)
                
                if not timeseries_data or 'data' not in timeseries_data:
                    continue
                
                # Get item name
                item_info = item_mapping.get(item_id, {}) if item_mapping else {}
                item_name = item_info.get('name', f"Item {item_id}")
                
                # Process data
                timestamps = []
                avg_prices = []
                
                for entry in timeseries_data['data']:
                    timestamp = datetime.fromtimestamp(entry['timestamp'])
                    
                    # Filter by date range
                    if days_back > 0:
                        cutoff_date = datetime.now() - timedelta(days=days_back)
                        if timestamp < cutoff_date:
                            continue
                    
                    timestamps.append(timestamp)
                    
                    # Calculate average price
                    high = entry.get('avgHighPrice', 0)
                    low = entry.get('avgLowPrice', 0)
                    avg_price = (high + low) / 2 if high and low else 0
                    avg_prices.append(avg_price)
                
                if timestamps and avg_prices:
                    # Add trace for this item
                    fig.add_trace(go.Scatter(
                        x=timestamps,
                        y=avg_prices,
                        name=item_name,
                        mode='lines',
                        line=dict(width=2)
                    ))
            
            if len(fig.data) == 0:
                print("No valid data found for comparison")
                return None
            
            # Update layout
            fig.update_layout(
                title=f"Item Price Comparison ({days_back} days)",
                xaxis_title="Date",
                yaxis_title="Average Price (GP)",
                height=600,
                showlegend=True,
                legend=dict(orientation="h", yanchor="bottom", y=1.02, xanchor="right", x=1)
            )
            
            # Format y-axis
            fig.update_yaxes(tickformat=",")
            
            # Save the graph
            filename = f"comparison_{'_'.join(map(str, item_ids))}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.html"
            filepath = os.path.join(self.graphs_dir, filename)
            
            pio.write_html(fig, filepath)
            
            print(f"Comparison graph saved: {filepath}")
            return filepath
            
        except Exception as e:
            print(f"Error creating comparison graph: {e}")
            return None
    
    def generate_all_popular_graphs(self, days_back: int = 30):
        """Generate graphs for all popular items"""
        prices = OSRSItemPrices()
        popular_items = prices.get_popular_items()
        
        print(f"Generating graphs for {len(popular_items)} popular items...")
        
        graph_paths = []
        for item_id in popular_items:
            graph_path = self.create_price_trend_graph(item_id, days_back)
            if graph_path:
                graph_paths.append(graph_path)
        
        # Create a comparison graph
        if len(popular_items) >= 3:
            self.create_comparison_graph(popular_items[:5], days_back)
        
        print(f"\nGenerated {len(graph_paths)} individual graphs and 1 comparison graph")
        return graph_paths

def main():
    """Main function for testing"""
    graphs = ItemTrendsGraphs()
    
    # Generate graphs for popular items
    graphs.generate_all_popular_graphs(days_back=7)

if __name__ == "__main__":
    main()