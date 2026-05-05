import json

# 1. Các hàm xử lý thực tế (Logic)
def get_weather(location):
    """Lấy nhiệt độ hiện tại"""
    return {"location": location, "temp": "28°C", "condition": "Nắng nhẹ"}

def get_forecast(location, days=3):
    """Lấy dự báo thời tiết trong n ngày tới"""
    return {
        "location": location, 
        "forecast": [
            {"day": "Ngày 1", "temp": "29°C", "desc": "Mưa rào"},
            {"day": "Ngày 2", "temp": "27°C", "desc": "Nhiều mây"},
        ]
    }

def get_air_quality(location):
    """Lấy chỉ số chất lượng không khí (AQI)"""
    return {"location": location, "aqi": 45, "status": "Tốt"}

def get_outfit_suggestion(temperature, condition):
    """Gợi ý trang phục dựa trên nhiệt độ và thời tiết"""
    # Xử lý chuỗi để lấy số nhiệt độ
    try:
        temp_value = float(temperature.replace("°C", "").replace("F", "").strip())
    except:
        temp_value = 25 # Mặc định nếu không parse được

    if temp_value < 15:
        return "Nên mặc áo khoác dày, khăn len và tất ấm."
    elif 15 <= temp_value <= 25:
        return "Áo khoác nhẹ hoặc áo sơ mi dài tay là lựa chọn tốt."
    else:
        return "Áo thun, quần short và kính râm để thoải mái nhất."

def get_flights(destination, origin="Hà Nội"):
    """Tìm thông tin chuyến bay giả lập"""
    return {
        "route": f"{origin} -> {destination}",
        "flights": [
            {"time": "08:00", "price": "1.200.000 VND", "airline": "Vietnam Airlines"},
            {"time": "15:30", "price": "900.000 VND", "airline": "Vietjet Air"}
        ]
    }

# 2. Mapping để gọi hàm nhanh
funcs = {
    "get_weather": get_weather,
    "get_forecast": get_forecast,
    "get_air_quality": get_air_quality,
    "get_outfit_suggestion": get_outfit_suggestion,
    "get_flights": get_flights
}

# 3. Danh sách cấu trúc Tools cho OpenAI
weather_tools = [
    {
        "type": "function",
        "function": {
            "name": "get_weather",
            "description": "Lấy nhiệt độ và tình trạng thời tiết hiện tại",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string", "description": "Tên thành phố"}
                },
                "required": ["location"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_forecast",
            "description": "Dự báo thời tiết cho nhiều ngày tới",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string"},
                    "days": {"type": "integer"}
                },
                "required": ["location"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_air_quality",
            "description": "Kiểm tra mức độ ô nhiễm không khí (AQI)",
            "parameters": {
                "type": "object",
                "properties": {
                    "location": {"type": "string"}
                },
                "required": ["location"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_outfit_suggestion",
            "description": "Gợi ý trang phục phù hợp với thời tiết",
            "parameters": {
                "type": "object",
                "properties": {
                    "temperature": {"type": "string", "description": "Nhiệt độ hiện tại (ví dụ: 25°C)"},
                    "condition": {"type": "string", "description": "Tình trạng thời tiết (ví dụ: Nắng)"}
                },
                "required": ["temperature", "condition"]
            }
        }
    },
    {
        "type": "function",
        "function": {
            "name": "get_flights",
            "description": "Tìm chuyến bay đến địa điểm mong muốn",
            "parameters": {
                "type": "object",
                "properties": {
                    "destination": {"type": "string", "description": "Điểm đến"},
                    "origin": {"type": "string", "description": "Điểm khởi hành", "default": "Hà Nội"}
                },
                "required": ["destination"]
            }
        }
    }
]
