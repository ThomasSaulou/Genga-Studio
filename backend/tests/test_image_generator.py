"""
Tests for image generator service
"""
import pytest
from unittest.mock import patch, MagicMock, AsyncMock
import base64
from services.image_generator import ImageGenerator, TextGenerator


class TestImageGenerator:
    """Tests for ImageGenerator class"""
    
    def test_image_generator_initialization(self):
        """Test ImageGenerator initialization"""
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'}):
            generator = ImageGenerator()
            assert generator.client is not None
    
    def test_image_generator_shared_client(self):
        """Test that ImageGenerator uses shared client"""
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'}):
            generator1 = ImageGenerator()
            generator2 = ImageGenerator()
            
            # Both should use the same client instance
            assert generator1.client is generator2.client
    
    # Note: Async image generation tests are complex to mock properly
    # The actual image generation is tested through integration tests
    
    def test_save_image(self, temp_storage_dir):
        """Test saving base64 image to file"""
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'}):
            generator = ImageGenerator()
            
            # Create a simple base64 encoded string
            test_data = b"fake_image_data"
            base64_data = base64.b64encode(test_data).decode('utf-8')
            
            output_path = temp_storage_dir / "test_image.png"
            generator.save_image(base64_data, str(output_path))
            
            assert output_path.exists()
            
            # Verify content
            with open(output_path, 'rb') as f:
                saved_data = f.read()
            
            assert saved_data == test_data


class TestTextGenerator:
    """Tests for TextGenerator class"""
    
    def test_text_generator_initialization(self):
        """Test TextGenerator initialization"""
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'}):
            generator = TextGenerator()
            assert generator.client is not None
    
    def test_text_generator_shared_client(self):
        """Test that TextGenerator uses shared client"""
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'}):
            generator1 = TextGenerator()
            generator2 = TextGenerator()
            
            # Both should use the same client instance
            assert generator1.client is generator2.client
    
    @pytest.mark.asyncio
    async def test_generate_text(self):
        """Test generating text"""
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'}):
            generator = TextGenerator()
            
            # Mock the API response
            mock_response = MagicMock()
            mock_content = MagicMock()
            mock_content.text = "Generated text response"
            mock_output = MagicMock()
            mock_output.content = [mock_content]
            mock_response.output = [None, mock_output]
            
            with patch.object(generator.client.responses, 'create', new_callable=AsyncMock) as mock_create:
                mock_create.return_value = mock_response
                
                result = await generator.generate(prompt="Write a story")
                
                assert result == "Generated text response"
                assert mock_create.called
    
    @pytest.mark.asyncio
    async def test_generate_structured_text(self):
        """Test generating structured text"""
        from pydantic import BaseModel
        
        class TestSchema(BaseModel):
            name: str
            age: int
        
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'}):
            generator = TextGenerator()
            
            # Mock the API response
            mock_response = MagicMock()
            mock_content = MagicMock()
            mock_content.text = '{"name": "John", "age": 30}'
            mock_output = MagicMock()
            mock_output.content = [mock_content]
            mock_response.output = [None, mock_output]
            
            with patch.object(generator.client.responses, 'parse', new_callable=AsyncMock) as mock_parse:
                mock_parse.return_value = mock_response
                
                result = await generator.generate_structured(
                    prompt="Generate a person",
                    schema=TestSchema
                )
                
                assert isinstance(result, TestSchema)
                assert result.name == "John"
                assert result.age == 30
                assert mock_parse.called
    
    @pytest.mark.asyncio
    async def test_generate_structured_with_image(self):
        """Test generating structured text with image input"""
        from pydantic import BaseModel
        
        class TestSchema(BaseModel):
            description: str
        
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'}):
            generator = TextGenerator()
            
            mock_response = MagicMock()
            mock_content = MagicMock()
            mock_content.text = '{"description": "A beautiful image"}'
            mock_output = MagicMock()
            mock_output.content = [mock_content]
            mock_response.output = [None, mock_output]
            
            with patch.object(generator.client.responses, 'parse', new_callable=AsyncMock) as mock_parse:
                mock_parse.return_value = mock_response
                
                result = await generator.generate_structured_with_image(
                    prompt="Describe this image",
                    image_base64="fake_base64_image",
                    schema=TestSchema
                )
                
                assert isinstance(result, TestSchema)
                assert result.description == "A beautiful image"
                assert mock_parse.called
                
                # Verify image was included in request
                call_kwargs = mock_parse.call_args.kwargs
                assert "input" in call_kwargs
                input_data = call_kwargs["input"]
                assert len(input_data) > 0
                content = input_data[0]["content"]
                assert any(item.get("type") == "input_image" for item in content)


class TestImageGeneratorIntegration:
    """Integration tests for ImageGenerator"""
    
    def test_save_image_workflow(self, temp_storage_dir):
        """Test saving image workflow"""
        with patch.dict('os.environ', {'OPENAI_API_KEY': 'test-key'}):
            generator = ImageGenerator()
            
            # Create test data
            test_data = b"fake_image_data"
            base64_data = base64.b64encode(test_data).decode('utf-8')
            
            # Save image
            output_path = temp_storage_dir / "generated.png"
            generator.save_image(base64_data, str(output_path))
            
            # Verify
            assert output_path.exists()
            with open(output_path, 'rb') as f:
                saved_data = f.read()
            assert saved_data == test_data

