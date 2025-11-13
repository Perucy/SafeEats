"""
OCR Service Module
Handles optical character recognition for food label images.
"""

import pytesseract
import cv2
import os
from PIL import Image, ImageEnhance
from typing import Optional
import io


class OCRService:
    """Service for extracting text from food label images"""

    def __init__(self, tesseract_cmd: Optional[str] = None):
        """
        Initialize OCR service

        Args:
            tesseract_cmd: Path to tesseract executable (optional)
        """
        if tesseract_cmd:
            pytesseract.pytesseract.tesseract_cmd = tesseract_cmd

    def extract_text_from_image(
        self,
        image_source,
        preprocess: bool = True
    ) -> str:
        """
        Extract text from an image

        Args:
            image_source: File path (str) or file-like object (BytesIO)
            preprocess: Whether to apply preprocessing (default: True)

        Returns:
            Extracted text string
        """
        try:
            # Load image
            if isinstance(image_source, str):
                img = Image.open(image_source)
            elif isinstance(image_source, bytes):
                img = Image.open(io.BytesIO(image_source))
            else:
                # Assume it's a file-like object
                img = Image.open(image_source)

            # Convert to RGB if necessary
            if img.mode not in ('RGB', 'L'):
                img = img.convert('RGB')

            # Convert to grayscale
            gray = img.convert('L')

            if preprocess:
                # Apply preprocessing
                gray = self._resize_image(gray)
                gray = self._adjust_brightness_contrast(gray)

            # OCR configuration
            # --oem 1: Use LSTM neural network
            # --psm 3: Fully automatic page segmentation
            config = '-l eng --oem 1 --psm 3'

            # Extract text
            text = pytesseract.image_to_string(gray, config=config)

            return text

        except Exception as e:
            raise ValueError(f"Error extracting text from image: {str(e)}")

    def _resize_image(
        self,
        image: Image.Image,
        min_height: int = 300,
        max_height: int = 2000,
        target_small: int = 300,
        target_large: int = 1200
    ) -> Image.Image:
        """
        Resize image to optimal size for OCR

        Args:
            image: PIL Image object
            min_height: Minimum height threshold
            max_height: Maximum height threshold
            target_small: Target height for small images
            target_large: Target height for large images

        Returns:
            Resized PIL Image
        """
        width, height = image.size

        if height < min_height:
            scale_factor = target_small / height
        elif height > max_height:
            scale_factor = target_large / height
        else:
            scale_factor = 1.0

        if scale_factor != 1.0:
            new_width = int(width * scale_factor)
            new_height = int(height * scale_factor)
            resized_image = image.resize(
                (new_width, new_height),
                Image.Resampling.LANCZOS
            )
            return resized_image
        else:
            return image

    def _adjust_brightness_contrast(
        self,
        image: Image.Image,
        brightness: float = 1.1,
        contrast: float = 1.1
    ) -> Image.Image:
        """
        Adjust image brightness and contrast for better OCR results

        Args:
            image: PIL Image object
            brightness: Brightness factor (1.0 = no change)
            contrast: Contrast factor (1.0 = no change)

        Returns:
            Enhanced PIL Image
        """
        # Enhance brightness
        brightness_enhancer = ImageEnhance.Brightness(image)
        bright_image = brightness_enhancer.enhance(brightness)

        # Enhance contrast
        contrast_enhancer = ImageEnhance.Contrast(bright_image)
        final_image = contrast_enhancer.enhance(contrast)

        return final_image

    def extract_text_with_confidence(
        self,
        image_source
    ) -> dict:
        """
        Extract text with confidence scores

        Args:
            image_source: File path or file-like object

        Returns:
            Dictionary with text and confidence information
        """
        try:
            # Load and preprocess image
            if isinstance(image_source, str):
                img = Image.open(image_source)
            else:
                img = Image.open(io.BytesIO(image_source))

            gray = img.convert('L')
            gray = self._resize_image(gray)
            gray = self._adjust_brightness_contrast(gray)

            # Get detailed OCR data
            config = '-l eng --oem 1 --psm 3'
            data = pytesseract.image_to_data(
                gray,
                config=config,
                output_type=pytesseract.Output.DICT
            )

            # Calculate average confidence
            confidences = [
                int(conf) for conf in data['conf']
                if conf != '-1' and conf.strip()
            ]
            avg_confidence = sum(confidences) / len(confidences) if confidences else 0

            # Extract text
            text = pytesseract.image_to_string(gray, config=config)

            return {
                "text": text,
                "confidence": round(avg_confidence, 2),
                "word_count": len([w for w in data['text'] if w.strip()])
            }

        except Exception as e:
            raise ValueError(f"Error extracting text with confidence: {str(e)}")
