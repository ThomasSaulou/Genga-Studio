"""
OpenAI Image Generation Client (GPT-5 / gpt-image-1)
Minimal implementation for generating and editing images.
Uses AsyncOpenAI for true parallel processing.
"""

from openai import AsyncOpenAI
import base64
from typing import List, Optional
import os
from pathlib import Path
from dotenv import load_dotenv
from pydantic import BaseModel
import json
# Load .env from backend directory
env_path = Path(__file__).resolve().parent.parent / ".env"
load_dotenv(env_path)


class OpenAIConfigError(Exception):
    """Raised when OpenAI API key is missing or invalid"""
    pass


class ImageGenerator:
    """Async client for OpenAI image generation using Responses API"""
    
    # Shared AsyncOpenAI client for all instances (singleton pattern)
    _shared_client: Optional[AsyncOpenAI] = None
    
    def __init__(self, api_key: Optional[str] = None):
        # Use a shared client instance to enable parallel requests
        if ImageGenerator._shared_client is None:
            if api_key is None:
                api_key = os.getenv("OPENAI_API_KEY")
            
            if not api_key:
                raise OpenAIConfigError(
                    "OpenAI API key not found. Please set OPENAI_API_KEY in backend/.env file. "
                    "Get your API key from https://platform.openai.com/api-keys"
                )
            
            if not api_key.startswith("sk-"):
                raise OpenAIConfigError(
                    "Invalid OpenAI API key format. API keys should start with 'sk-'. "
                    "Please check your OPENAI_API_KEY in backend/.env file."
                )
            
            ImageGenerator._shared_client = AsyncOpenAI(api_key=api_key)
            print("🔧 Initialized shared AsyncOpenAI client")
        
        self.client = ImageGenerator._shared_client
    
    async def generate(
        self,
        prompt: str,
        images: Optional[List[str]] = None,  # List of base64 strings
        input_fidelity: str = "low",  # "low" or "high"
        previous_response_id: Optional[str] = None,
        quality: str = "auto",  # "low", "medium", "high", "auto"
        size: str = "auto",  # "1024x1024", "1024x1536", "1536x1024", "auto"
        background: str = "opaque",  # "transparent" or "opaque"
        model: str = "gpt-5",  # "gpt-5" or "gpt-4o" (gpt-5 requires org verification)
    ) -> dict:
        """
        Generate or edit an image using GPT-5
        
        Args:
            prompt: Text prompt for generation
            images: Optional list of base64-encoded images
            input_fidelity: "low" or "high" (for preserving input image details)
            previous_response_id: For multi-turn editing
            quality: Image quality
            size: Image dimensions
            background: "transparent" or "opaque"
            
        Returns:
            dict with:
                - image_base64: Generated image as base64 string
                - response_id: Response ID for multi-turn editing
                - revised_prompt: AI-revised prompt
        """
        # Build content
        content = [{"type": "input_text", "text": prompt}]
        #mock calls for testing
        # image_base64 = base64.b64encode(b"test").decode("utf-8")
        # return {
        #     "image_base64": image_base64,
        #     "response_id": "test",
        #     "revised_prompt": "test"
        # }
        
        # Add images if provided
        if images:
            for img_b64 in images:
                content.append({
                    "type": "input_image",
                    "image_url": f"data:image/png;base64,{img_b64}"
                })
        
        # Build input
        input_data = [{"role": "user", "content": content}] if images else prompt
        
        # Build tools config
        tools = [{
            "type": "image_generation",
            "input_fidelity": input_fidelity,
            "quality": "auto",
            "size": size,
            "background": background
        }]
        
        # Create request
        kwargs = {
            "model": model,
            "input": input_data,
            "tools": tools
        }
        
        if previous_response_id:
            kwargs["previous_response_id"] = previous_response_id
        
        # Call API asynchronously
        response = await self.client.responses.create(**kwargs)
        
        # Extract image
        image_calls = [
            output for output in response.output
            if output.type == "image_generation_call"
        ]
        
        if not image_calls:
            raise ValueError("No image generated")
        
        call = image_calls[0]
        
        return {
            "image_base64": call.result,
            "response_id": response.id,
            "revised_prompt": getattr(call, "revised_prompt", None)
        }
    
    def save_image(self, image_base64: str, output_path: str):
        """Save base64 image to file"""
        with open(output_path, "wb") as f:
            f.write(base64.b64decode(image_base64))


class TextGenerator:
    """Async client for OpenAI text generation using Responses API"""
    
    # Shared AsyncOpenAI client for all instances (singleton pattern)
    _shared_client: Optional[AsyncOpenAI] = None
    
    def __init__(self, api_key: Optional[str] = None):
        # Use a shared client instance to enable parallel requests
        if TextGenerator._shared_client is None:
            if api_key is None:
                api_key = os.getenv("OPENAI_API_KEY")
            
            if not api_key:
                raise OpenAIConfigError(
                    "OpenAI API key not found. Please set OPENAI_API_KEY in backend/.env file. "
                    "Get your API key from https://platform.openai.com/api-keys"
                )
            
            if not api_key.startswith("sk-"):
                raise OpenAIConfigError(
                    "Invalid OpenAI API key format. API keys should start with 'sk-'. "
                    "Please check your OPENAI_API_KEY in backend/.env file."
                )
            
            TextGenerator._shared_client = AsyncOpenAI(api_key=api_key)
            print("🔧 Initialized shared AsyncOpenAI client for text")
        
        self.client = TextGenerator._shared_client
    
    async def generate(self, prompt: str) -> str:
        """Generate text using GPT-5"""
        response = await self.client.responses.create(model="gpt-5", reasoning={"effort": "low"}, input=[{"role": "user", "content": prompt}])
        return response.output[1].content[0].text
    
    async def generate_structured(self, prompt: str, schema: BaseModel) -> dict:
        """Generate text using GPT-5 and return a structured output"""
        response = await self.client.responses.parse(model="gpt-5", reasoning={"effort": "low"},input=[{"role": "user", "content": prompt}], text_format=schema)
        result = response.output[1].content[0].text
        return schema(**json.loads(result))
    
    async def generate_structured_with_image(self, prompt: str, image_base64: str, schema: BaseModel) -> dict:
        """Generate structured text using GPT-5 with image input (vision)"""
        content = [
            {"type": "input_text", "text": prompt},
            {"type": "input_image", "image_url": f"data:image/png;base64,{image_base64}"}
        ]
        
        response = await self.client.responses.parse(
            model="gpt-5",
            reasoning={"effort": "low"},
            input=[{"role": "user", "content": content}],
            text_format=schema
        )
        
        result = response.output[1].content[0].text
        return schema(**json.loads(result))

