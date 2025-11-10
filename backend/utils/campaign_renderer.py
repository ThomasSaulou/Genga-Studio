"""
Campaign renderer using HTML template and Playwright
Renders campaign_preview.html template to PNG with custom parameters
"""

from playwright.sync_api import sync_playwright
from pathlib import Path
from PIL import Image
import base64
from typing import Optional, Literal
from pydantic import BaseModel, Field
import os



class CampaignRenderInput(BaseModel):
    """Input model for campaign rendering."""
    
    image_path: str = Field(
        ...,
        description="Path to the background image"
    )
    output_path: str = Field(
        ...,
        description="Path where the output PNG will be saved"
    )
    campaign_message: str = Field(
        ...,
        description="Main campaign message text to display"
    )
    primary_color: str = Field(
        default="#FFFFFF",
        description="Primary text color in hex format (e.g., #FFFFFF)"
    )
    secondary_color: str = Field(
        default="#00A86B",
        description="Secondary/accent color for borders in hex format (e.g., #00A86B)"
    )
    logo_url: Optional[str] = Field(
        default=None,
        description="Optional path to logo image"
    )
    position: Literal["bottom-left", "bottom-right", "top-left", "top-right", "center"] = Field(
        default="bottom-left",
        description="Position of the text overlay on the image"
    )
    font_family: str = Field(
        default="Poppins",
        description="Google Fonts family name (e.g., Poppins, Montserrat, Roboto)"
    )
    
    class Config:
        json_schema_extra = {
            "example": {
                "image_path": "input.png",
                "output_path": "output.png",
                "campaign_message": "Start your day fresh and focused",
                "primary_color": "#FFFFFF",
                "secondary_color": "#00A86B",
                "logo_url": "logo.png",
                "position": "bottom-left",
                "font_family": "Poppins"
            }
        }


class CampaignRenderer:
    """Render campaign HTML template to PNG with custom parameters."""
    
    # Path to template file
    TEMPLATE_PATH = Path(__file__).parent / "templates" / "campaign_template.html"
    
    @staticmethod
    def render_from_model(input_model: CampaignRenderInput) -> str:
        """
        Render campaign using a Pydantic input model.
        
        Args:
            input_model: CampaignRenderInput model with all parameters
            
        Returns:
            Path to output image
        """
        return CampaignRenderer.render_campaign(
            image_path=input_model.image_path,
            output_path=input_model.output_path,
            campaign_message=input_model.campaign_message,
            primary_color=input_model.primary_color,
            secondary_color=input_model.secondary_color,
            logo_url=input_model.logo_url,
            position=input_model.position,
            font_family=input_model.font_family,
        )
    
    @staticmethod
    def render_campaign(
        image_path: str,
        output_path: str,
        campaign_message: str,
        primary_color: str = "#FFFFFF",
        secondary_color: str = "#00A86B",
        logo_url: Optional[str] = None,
        position: Literal["bottom-left", "bottom-right", "top-left", "top-right", "center"] = "bottom-left",
        font_family: str = "Poppins",
    ) -> str:
        """
        Render campaign using HTML template.
        
        Args:
            image_path: Path to background image
            output_path: Path to save output PNG
            campaign_message: Campaign message text
            primary_color: Text color (hex)
            secondary_color: Accent/border color (hex)
            logo_url: Optional logo image path or URL
            position: Text position on image
            font_family: Font family to use
            
        Returns:
            Path to output image
        """
        # Get image dimensions to preserve aspect ratio
        with Image.open(image_path) as img:
            img_width, img_height = img.size
            aspect_ratio = img_width / img_height
        
        # Determine viewport size based on aspect ratio
        if abs(aspect_ratio - 16/9) < 0.1:
            # 16:9 landscape
            viewport_width = 1920
            viewport_height = 1080
            ratio_class = "ratio-16-9"
        elif abs(aspect_ratio - 9/16) < 0.1:
            # 9:16 portrait
            viewport_width = 1080
            viewport_height = 1920
            ratio_class = "ratio-9-16"
        elif abs(aspect_ratio - 1) < 0.1:
            # 1:1 square
            viewport_width = 1080
            viewport_height = 1080
            ratio_class = "ratio-1-1"
        else:
            # Use actual dimensions
            viewport_width = img_width
            viewport_height = img_height
            # Determine closest ratio
            if aspect_ratio > 1.5:
                ratio_class = "ratio-16-9"
            elif aspect_ratio < 0.7:
                ratio_class = "ratio-9-16"
            else:
                ratio_class = "ratio-1-1"
        
        # Read and encode image
        with open(image_path, 'rb') as f:
            img_data = base64.b64encode(f.read()).decode()
        
        ext = Path(image_path).suffix.lower()
        mime_type = {
            '.png': 'image/png',
            '.jpg': 'image/jpeg',
            '.jpeg': 'image/jpeg',
            '.webp': 'image/webp'
        }.get(ext, 'image/png')
        
        # Encode logo if provided
        logo_data_url = ""
        if logo_url and Path(logo_url).exists():
            with open(logo_url, 'rb') as f:
                logo_data = base64.b64encode(f.read()).decode()
            logo_ext = Path(logo_url).suffix.lower()
            logo_mime = {
                '.png': 'image/png',
                '.jpg': 'image/jpeg',
                '.jpeg': 'image/jpeg',
                '.svg': 'image/svg+xml'
            }.get(logo_ext, 'image/png')
            logo_data_url = f'data:{logo_mime};base64,{logo_data}'
        
        # Position mapping
        position_styles = {
            "bottom-left": {
                "left": "5%",
                "bottom": "12%",
                "right": "auto",
                "top": "auto",
                "max-width": "50%"
            },
            "bottom-right": {
                "right": "5%",
                "bottom": "12%",
                "left": "auto",
                "top": "auto",
                "max-width": "50%"
            },
            "top-left": {
                "left": "5%",
                "top": "12%",
                "right": "auto",
                "bottom": "auto",
                "max-width": "50%"
            },
            "top-right": {
                "right": "5%",
                "top": "12%",
                "left": "auto",
                "bottom": "auto",
                "max-width": "50%"
            },
            "center": {
                "left": "50%",
                "top": "50%",
                "transform": "translate(-50%, -50%)",
                "right": "auto",
                "bottom": "auto",
                "max-width": "80%",
                "text-align": "center"
            }
        }
        
        pos_style = position_styles.get(position, position_styles["bottom-left"])
        pos_css = "; ".join([f"{k}: {v}" for k, v in pos_style.items()])
        
        # Load HTML template
        if not CampaignRenderer.TEMPLATE_PATH.exists():
            raise FileNotFoundError(f"Template not found: {CampaignRenderer.TEMPLATE_PATH}")
        
        with open(CampaignRenderer.TEMPLATE_PATH, 'r', encoding='utf-8') as f:
            html_template = f.read()
        
        # Prepare logo HTML
        logo_html = ""
        if logo_data_url:
            logo_html = f'<div class="logo-badge"><img src="{logo_data_url}" alt="Logo"></div>'
        
        # Replace template variables
        html_content = html_template.replace('{{FONT_FAMILY}}', font_family.replace(' ', '+'))
        html_content = html_content.replace('{{FONT_FAMILY_NAME}}', font_family)
        html_content = html_content.replace('{{VIEWPORT_WIDTH}}', str(viewport_width))
        html_content = html_content.replace('{{VIEWPORT_HEIGHT}}', str(viewport_height))
        html_content = html_content.replace('{{POSITION_CSS}}', pos_css)
        html_content = html_content.replace('{{PRIMARY_COLOR}}', primary_color)
        html_content = html_content.replace('{{SECONDARY_COLOR}}', secondary_color)
        html_content = html_content.replace('{{RATIO_CLASS}}', ratio_class)
        html_content = html_content.replace('{{IMAGE_DATA_URL}}', f'data:{mime_type};base64,{img_data}')
        html_content = html_content.replace('{{LOGO_HTML}}', logo_html)
        html_content = html_content.replace('{{CAMPAIGN_MESSAGE}}', campaign_message)
        
        # Render with Playwright
        with sync_playwright() as p:
            browser = p.chromium.launch()
            page = browser.new_page(viewport={'width': viewport_width, 'height': viewport_height})
            page.set_content(html_content)
            page.wait_for_timeout(500)  # Wait for fonts and rendering
            page.screenshot(path=output_path, full_page=False)
            browser.close()
        
        return output_path


def render_campaign_to_png(
    image_path: str = None,
    output_path: str = None,
    campaign_message: str = None,
    primary_color: str = "#FFFFFF",
    secondary_color: str = "#00A86B",
    logo_url: Optional[str] = None,
    position: Literal["bottom-left", "bottom-right", "top-left", "top-right", "center"] = "bottom-left",
    font_family: str = "Poppins",
    input_model: Optional[CampaignRenderInput] = None,
) -> str:
    """
    Convenience function to render campaign.
    
    Can be called with either individual parameters OR a CampaignRenderInput model.
    
    Args:
        image_path: Path to background image
        output_path: Path to save output PNG
        campaign_message: Campaign message text
        primary_color: Text color (hex)
        secondary_color: Accent/border color (hex)
        logo_url: Optional logo image path
        position: Text position on image
        font_family: Font family to use
        input_model: Optional CampaignRenderInput model (overrides other params)
        
    Returns:
        Path to output image
        
    Examples:
        # Using individual parameters
        render_campaign_to_png(
            image_path="input.png",
            output_path="output.png",
            campaign_message="Hello World"
        )
        
        # Using input model
        input_data = CampaignRenderInput(
            image_path="input.png",
            output_path="output.png",
            campaign_message="Hello World"
        )
        render_campaign_to_png(input_model=input_data)
    """
    # If input_model is provided, use it
    if input_model is not None:
        return CampaignRenderer.render_from_model(input_model)
    
    # Otherwise use individual parameters
    if image_path is None or output_path is None or campaign_message is None:
        raise ValueError("Either provide input_model OR all required parameters (image_path, output_path, campaign_message)")
    
    return CampaignRenderer.render_campaign(
        image_path=image_path,
        output_path=output_path,
        campaign_message=campaign_message,
        primary_color=primary_color,
        secondary_color=secondary_color,
        logo_url=logo_url,
        position=position,
        font_family=font_family,
    )


if __name__ == "__main__":
    # Example usage
    print("🎨 Testing campaign renderer\n")
    
    render_campaign_to_png(
        image_path="backend/test.png",
        output_path="test_outputs/campaign_test.png",
        campaign_message="Start your day fresh and focused — with the natural energy of GreenTea+.",
        primary_color="#FFFFFF",
        secondary_color="#00A86B",
        position="bottom-left",
        font_family="Poppins"
    )
    
    print("✅ Campaign rendered successfully!")

