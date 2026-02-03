# backend/item_prices.py
import requests
import json
import os
import time
from datetime import datetime
from typing import Dict, Any, List, Optional

class OSRSItemPrices:
    """Class to handle OSRS item price data fetching and storage"""
    
    def __init__(self):
        self.base_url = "https://prices.runescape.wiki/api/v1/osrs"
        self.data_dir = "backend/item_prices_data"
        os.makedirs(self.data_dir, exist_ok=True)
    
    def get_latest_prices(self, item_ids: List[int] = None) -> Optional[Dict[str, Any]]:
        """Get latest prices for items"""
        try:
            if item_ids:
                # Get specific items
                item_ids_str = ','.join(map(str, item_ids))
                url = f"{self.base_url}/latest?id={item_ids_str}"
            else:
                # Get all items
                url = f"{self.base_url}/latest"
            
            headers = {
                'User-Agent': 'OSRSTracker/1.0 (https://github.com/your-repo; contact@email.com)',
                'Accept': 'application/json'
            }
            
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching latest prices: {e}")
            return None
    
    def get_item_timeseries(self, item_id: int, timestep: str = "5m") -> Optional[Dict[str, Any]]:
        """Get historical price data for a specific item"""
        try:
            url = f"{self.base_url}/timeseries?timestep={timestep}&id={item_id}"
            
            headers = {
                'User-Agent': 'OSRSTracker/1.0 (https://github.com/your-repo; contact@email.com)',
                'Accept': 'application/json'
            }
            
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            return response.json()
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching timeseries for item {item_id}: {e}")
            return None
    
    def get_item_mapping(self) -> Optional[Dict[int, Dict]]:
        """Get item ID to name mapping"""
        try:
            url = f"{self.base_url}/mapping"
            
            headers = {
                'User-Agent': 'OSRSTracker/1.0 (https://github.com/your-repo; contact@email.com)',
                'Accept': 'application/json'
            }
            
            response = requests.get(url, headers=headers, timeout=30)
            response.raise_for_status()
            
            # Convert list to dict with ID as key
            items_list = response.json()
            items_dict = {item['id']: item for item in items_list}
            
            return items_dict
            
        except requests.exceptions.RequestException as e:
            print(f"Error fetching item mapping: {e}")
            return None
    
    def save_prices_to_json(self, prices_data: Dict[str, Any], filename: str = None):
        """Save price data to JSON file"""
        if not filename:
            timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"prices_{timestamp}.json"
        
        filepath = os.path.join(self.data_dir, filename)
        
        # Add metadata
        prices_data['metadata'] = {
            'fetched_at': datetime.now().isoformat(),
            'source': 'OSRS Wiki API',
            'data_type': 'item_prices'
        }
        
        with open(filepath, 'w') as json_file:
            json.dump(prices_data, json_file, indent=4)
        
        print(f"Price data saved to {filepath}")
    
    def save_timeseries_to_json(self, item_id: int, timeseries_data: Dict[str, Any]):
        """Save timeseries data to JSON file"""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
        filename = f"timeseries_{item_id}_{timestamp}.json"
        filepath = os.path.join(self.data_dir, filename)
        
        # Add metadata
        timeseries_data['metadata'] = {
            'item_id': item_id,
            'fetched_at': datetime.now().isoformat(),
            'source': 'OSRS Wiki API',
            'data_type': 'timeseries'
        }
        
        with open(filepath, 'w') as json_file:
            json.dump(timeseries_data, json_file, indent=4)
        
        print(f"Timeseries data for item {item_id} saved to {filepath}")
    
    def get_popular_items(self) -> List[int]:
        """Return a list of popular item IDs for demonstration"""
        # Common OSRS items: Abyssal whip, Dragon scimitar, Bandos chestplate, etc.
        popular_items = [
            4151,  # Abyssal whip
            4587,  # Dragon scimitar
            11840, # Dragon boots
            11832, # Bandos chestplate
            11834, # Bandos tassets
            11836, # Armadyl helmet
            11838, # Armadyl chestplate
            11802, # Armadyl chainskirt
            11804, # Godsword blade
            11806, # Armadyl godsword
            11808, # Bandos godsword
            11810, # Saradomin godsword
            11812, # Zamorak godsword
            11814, # Dragon claws
            11816, # Dragon warhammer
            11818, # Elder maul
            11820, # Kodai wand
            11822, # Twisted bow
            11824, # Scythe of vitur
            11826, # Ghrazi rapier
        ]
        return popular_items

def main():
    """Main function for testing"""
    prices = OSRSItemPrices()
    
    # Get item mapping
    print("Fetching item mapping...")
    item_mapping = prices.get_item_mapping()
    if item_mapping:
        print(f"Got mapping for {len(item_mapping)} items")
    
    # Get popular items
    popular_items = prices.get_popular_items()
    print(f"Fetching prices for {len(popular_items)} popular items...")
    
    # Get latest prices
    latest_prices = prices.get_latest_prices(popular_items)
    if latest_prices:
        prices.save_prices_to_json(latest_prices)
        
        # Display sample prices
        print("\nSample prices:")
        for item_id, price_data in list(latest_prices['data'].items())[:5]:
            item_name = item_mapping.get(int(item_id), {}).get('name', 'Unknown')
            high_price = price_data.get('high', 'N/A')
            low_price = price_data.get('low', 'N/A')
            print(f"{item_name}: High={high_price:,}, Low={low_price:,}")
    
    # Get timeseries for first item
    if popular_items:
        print(f"\nFetching timeseries for item {popular_items[0]}...")
        timeseries = prices.get_item_timeseries(popular_items[0])
        if timeseries:
            prices.save_timeseries_to_json(popular_items[0], timeseries)

if __name__ == "__main__":
    main()