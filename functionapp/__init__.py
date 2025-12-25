import json
import random
import colorsys
from typing import List, Dict
import azure.functions as func

app = func.FunctionApp()

@app.route(route="palette", methods=["GET"], auth_level=func.AuthLevel.ANONYMOUS)
def generate_palette(req: func.HttpRequest) -> func.HttpResponse:
    """
    Generate a color palette based on query parameters.
    
    Query params:
    - count: number of colors (default: 5)
    - scheme: monochromatic, analogous, complementary, triadic, random (default: random)
    - format: hex, rgb, hsl (default: hex)
    """
    
    try:
        count = int(req.params.get('count', 5))
        scheme = req.params.get('scheme', 'random').lower()
        format_type = req.params.get('format', 'hex').lower()
        
        if count < 1 or count > 10:
            return func.HttpResponse(
                json.dumps({"error": "Count must be between 1 and 10"}),
                status_code=400,
                mimetype="application/json"
            )
        
        palette = generate_color_scheme(count, scheme)
        formatted_palette = format_colors(palette, format_type)
        
        response = {
            "palette": formatted_palette,
            "scheme": scheme,
            "count": count,
            "format": format_type
        }
        
        return func.HttpResponse(
            json.dumps(response),
            status_code=200,
            mimetype="application/json"
        )
        
    except Exception as e:
        return func.HttpResponse(
            json.dumps({"error": str(e)}),
            status_code=500,
            mimetype="application/json"
        )


def generate_color_scheme(count: int, scheme: str) -> List[tuple]:
    """Generate colors based on the selected scheme."""
    
    base_hue = random.random()
    
    if scheme == "monochromatic":
        colors = []
        for i in range(count):
            saturation = 0.5 + (i / count) * 0.5
            lightness = 0.3 + (i / count) * 0.4
            colors.append((base_hue, saturation, lightness))
        return colors
    
    elif scheme == "analogous":
        colors = []
        for i in range(count):
            hue = (base_hue + (i * 0.08)) % 1.0
            colors.append((hue, 0.7, 0.5))
        return colors
    
    elif scheme == "complementary":
        colors = []
        for i in range(count):
            if i % 2 == 0:
                hue = base_hue
            else:
                hue = (base_hue + 0.5) % 1.0
            lightness = 0.4 + (i / count) * 0.2
            colors.append((hue, 0.7, lightness))
        return colors
    
    elif scheme == "triadic":
        colors = []
        base_hues = [base_hue, (base_hue + 0.333) % 1.0, (base_hue + 0.666) % 1.0]
        for i in range(count):
            hue = base_hues[i % 3]
            lightness = 0.4 + (i / count) * 0.2
            colors.append((hue, 0.7, lightness))
        return colors
    
    else:  # random
        colors = []
        for _ in range(count):
            hue = random.random()
            saturation = 0.5 + random.random() * 0.4
            lightness = 0.4 + random.random() * 0.3
            colors.append((hue, saturation, lightness))
        return colors


def format_colors(colors: List[tuple], format_type: str) -> List[Dict]:
    """Format colors in the requested format."""
    
    formatted = []
    
    for hsl in colors:
        rgb = colorsys.hls_to_rgb(hsl[0], hsl[2], hsl[1])
        r, g, b = int(rgb[0] * 255), int(rgb[1] * 255), int(rgb[2] * 255)
        
        color_dict = {}
        
        if format_type == "hex":
            color_dict["value"] = f"#{r:02x}{g:02x}{b:02x}"
        elif format_type == "rgb":
            color_dict["value"] = f"rgb({r}, {g}, {b})"
        elif format_type == "hsl":
            h = int(hsl[0] * 360)
            s = int(hsl[1] * 100)
            l = int(hsl[2] * 100)
            color_dict["value"] = f"hsl({h}, {s}%, {l}%)"
        else:
            color_dict["value"] = f"#{r:02x}{g:02x}{b:02x}"
        
        formatted.append(color_dict)
    
    return formatted