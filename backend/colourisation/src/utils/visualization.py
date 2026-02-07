"""
PADCOM - Visualization Utilities
Display colorized X-rays with legend and mandatory medical disclaimer
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.patches as mpatches
from matplotlib.gridspec import GridSpec
from PIL import Image, ImageDraw, ImageFont
import cv2
from pathlib import Path
from typing import Optional, Tuple, List, Dict
import logging

logger = logging.getLogger(__name__)


# MANDATORY DISCLAIMER (DO NOT MODIFY)
MEDICAL_DISCLAIMER = (
    "Colour overlay represents AI-derived risk estimation and visual interpretation.\n"
    "It does not represent real tissue colour or anatomical reconstruction."
)


class XRayVisualizer:
    """
    Create publication-quality visualizations of colorized chest X-rays.
    
    MANDATORY COMPONENTS:
    1. Side-by-side: original grayscale + overlay
    2. Color legend with bin meanings
    3. Medical disclaimer
    """
    
    def __init__(self, dpi: int = 300):
        """
        Initialize visualizer.
        
        Args:
            dpi: Resolution for saved images
        """
        self.dpi = dpi
    
    def visualize_with_legend(self,
                             grayscale_image: np.ndarray,
                             colorized_image: np.ndarray,
                             color_bins: List[Dict],
                             title: str = "PADCOM Chest X-ray Colorization",
                             show_disclaimer: bool = True,
                             save_path: Optional[Path] = None) -> plt.Figure:
        """
        Create comprehensive visualization with legend and disclaimer.
        
        Args:
            grayscale_image: Original grayscale X-ray (2D)
            colorized_image: Colorized result (RGB)
            color_bins: Color legend information
            title: Figure title
            show_disclaimer: Include medical disclaimer
            save_path: Optional path to save figure
            
        Returns:
            matplotlib Figure object
        """
        # Create figure with custom layout
        fig = plt.figure(figsize=(16, 8))
        gs = GridSpec(3, 3, figure=fig, hspace=0.3, wspace=0.3,
                     height_ratios=[0.05, 0.85, 0.10])
        
        # Title
        ax_title = fig.add_subplot(gs[0, :])
        ax_title.text(0.5, 0.5, title, ha='center', va='center',
                     fontsize=16, fontweight='bold')
        ax_title.axis('off')
        
        # Original grayscale
        ax_gray = fig.add_subplot(gs[1, 0])
        ax_gray.imshow(grayscale_image, cmap='gray')
        ax_gray.set_title('Original Grayscale\n(Primary Diagnostic Reference)', 
                         fontsize=12, fontweight='bold')
        ax_gray.axis('off')
        
        # Colorized overlay
        ax_color = fig.add_subplot(gs[1, 1])
        ax_color.imshow(colorized_image)
        ax_color.set_title('AI-Derived Risk Overlay\n(Interpretation Aid)', 
                          fontsize=12, fontweight='bold')
        ax_color.axis('off')
        
        # Legend
        ax_legend = fig.add_subplot(gs[1, 2])
        self._draw_legend(ax_legend, color_bins)
        
        # Disclaimer
        if show_disclaimer:
            ax_disclaimer = fig.add_subplot(gs[2, :])
            self._draw_disclaimer(ax_disclaimer)
        
        plt.tight_layout()
        
        # Save if path provided
        if save_path:
            plt.savefig(save_path, dpi=self.dpi, bbox_inches='tight')
            logger.info(f"Visualization saved to {save_path}")
        
        return fig
    
    def _draw_legend(self, ax: plt.Axes, color_bins: List[Dict]):
        """Draw color legend."""
        ax.axis('off')
        ax.set_xlim(0, 1)
        ax.set_ylim(0, len(color_bins) + 1)
        
        # Title
        ax.text(0.5, len(color_bins) + 0.5, 'Risk Level Legend',
               ha='center', va='center', fontsize=12, fontweight='bold')
        
        # Color bins
        for i, bin_info in enumerate(reversed(color_bins)):
            y_pos = len(color_bins) - i - 0.5
            
            # Color patch
            rgb_normalized = tuple(c / 255.0 for c in bin_info['rgb'])
            rect = mpatches.Rectangle((0.05, y_pos - 0.3), 0.15, 0.6,
                                     facecolor=rgb_normalized, edgecolor='black', linewidth=1)
            ax.add_patch(rect)
            
            # Text
            text = f"{bin_info['meaning']}\n({bin_info['range']})"
            ax.text(0.25, y_pos, text, ha='left', va='center', fontsize=10)
    
    def _draw_disclaimer(self, ax: plt.Axes):
        """Draw medical disclaimer."""
        ax.axis('off')
        ax.text(0.5, 0.5, MEDICAL_DISCLAIMER,
               ha='center', va='center', fontsize=10,
               bbox=dict(boxstyle='round', facecolor='yellow', alpha=0.3),
               style='italic', wrap=True)
    
    def create_simple_overlay(self,
                             grayscale_image: np.ndarray,
                             colorized_image: np.ndarray,
                             alpha: float = 0.5) -> np.ndarray:
        """
        Create simple 50/50 overlay comparison.
        
        Args:
            grayscale_image: Original (2D)
            colorized_image: Colorized (RGB)
            alpha: Blending factor
            
        Returns:
            Blended RGB image
        """
        # Convert grayscale to RGB
        gray_rgb = cv2.cvtColor(
            ((grayscale_image / np.max(grayscale_image)) * 255).astype(np.uint8),
            cv2.COLOR_GRAY2RGB
        )
        
        # Blend
        blended = cv2.addWeighted(gray_rgb, 1 - alpha, colorized_image, alpha, 0)
        
        return blended
    
    def save_output(self,
                   image: np.ndarray,
                   save_path: Path,
                   format: str = 'png'):
        """
        Save image to file.
        
        Args:
            image: RGB image to save
            save_path: Output path
            format: Image format ('png', 'jpg')
        """
        save_path = Path(save_path)
        save_path.parent.mkdir(parents=True, exist_ok=True)
        
        # Convert RGB to BGR for OpenCV
        if len(image.shape) == 3:
            image_bgr = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
        else:
            image_bgr = image
        
        cv2.imwrite(str(save_path), image_bgr)
        logger.info(f"Image saved to {save_path}")
    
    def create_full_visualization(self,
                                 original_image: np.ndarray,
                                 colorized_image: np.ndarray,
                                 probability_map: np.ndarray,
                                 lung_mask: np.ndarray,
                                 output_path: Path,
                                 title: str = "PADCOM Chest X-ray Analysis"):
        """
        Create comprehensive visualization with all components.
        
        Wrapper method for the module-level create_full_visualization function.
        
        Args:
            original_image: Original grayscale X-ray (2D)
            colorized_image: Colorized result (RGB)
            probability_map: Probability map [0, 1]
            lung_mask: Binary lung mask
            output_path: Path to save visualization
            title: Figure title
        """
        create_full_visualization(
            original_image=original_image,
            colorized_image=colorized_image,
            probability_map=probability_map,
            lung_mask=lung_mask,
            output_path=output_path,
            title=title
        )


def create_annotated_output(grayscale_image: np.ndarray,
                           colorized_image: np.ndarray,
                           probability_map: np.ndarray,
                           lung_mask: np.ndarray,
                           color_bins: List[Dict],
                           output_path: Path,
                           metadata: Optional[Dict] = None):
    """
    Create complete annotated output with all visualizations.
    
    Args:
        grayscale_image: Original X-ray
        colorized_image: Colorized result
        probability_map: Probability map
        lung_mask: Lung segmentation
        color_bins: Color legend info
        output_path: Save path
        metadata: Optional image metadata
    """
    visualizer = XRayVisualizer(dpi=300)
    
    # Create main visualization
    title = "PADCOM - Medical Chest X-ray Colorization"
    if metadata and 'PatientID' in metadata:
        title += f" | Patient: {metadata['PatientID']}"
    
    fig = visualizer.visualize_with_legend(
        grayscale_image=grayscale_image,
        colorized_image=colorized_image,
        color_bins=color_bins,
        title=title,
        show_disclaimer=True,
        save_path=output_path
    )
    
    plt.close(fig)
    
    # Save individual components
    base_path = output_path.parent / output_path.stem
    
    # Grayscale
    cv2.imwrite(str(base_path) + '_grayscale.png',
               ((grayscale_image / np.max(grayscale_image)) * 255).astype(np.uint8))
    
    # Colorized
    visualizer.save_output(colorized_image, base_path / '_colorized.png')
    
    # Probability map
    prob_colored = plt.cm.jet(probability_map)[:, :, :3] * 255
    visualizer.save_output(prob_colored.astype(np.uint8), 
                          str(base_path) + '_probability_map.png')
    
    # Lung mask
    cv2.imwrite(str(base_path) + '_lung_mask.png', lung_mask * 255)
    
    logger.info(f"All outputs saved to {base_path}")


def add_text_overlay(image: np.ndarray,
                    text: str,
                    position: Tuple[int, int] = (10, 30),
                    font_size: int = 20,
                    color: Tuple[int, int, int] = (255, 255, 255)) -> np.ndarray:
    """
    Add text overlay to image.
    
    Args:
        image: RGB image
        text: Text to add
        position: (x, y) position
        font_size: Font size
        color: Text color (R, G, B)
        
    Returns:
        Image with text overlay
    """
    result = image.copy()
    
    # Use OpenCV for simple text
    cv2.putText(result, text, position, cv2.FONT_HERSHEY_SIMPLEX,
               font_size / 30, color, 2, cv2.LINE_AA)
    
    return result


def create_full_visualization(original_image: np.ndarray,
                              colorized_image: np.ndarray,
                              probability_map: np.ndarray,
                              lung_mask: np.ndarray,
                              output_path: Path,
                              title: str = "PADCOM Chest X-ray Analysis"):
    """
    Create comprehensive visualization with all components.
    
    This is the primary visualization function that creates a complete
    figure showing original, colorized, probability map, and legend.
    
    Args:
        original_image: Original grayscale X-ray (2D)
        colorized_image: Colorized result (RGB)
        probability_map: Probability map [0, 1]
        lung_mask: Binary lung mask
        output_path: Path to save visualization
        title: Figure title
    """
    from ..colorization.color_mapping import COLOR_BINS
    
    # Create figure
    fig = plt.figure(figsize=(20, 10))
    gs = GridSpec(3, 4, figure=fig, hspace=0.35, wspace=0.3,
                 height_ratios=[0.05, 0.80, 0.15])
    
    # Title
    ax_title = fig.add_subplot(gs[0, :])
    ax_title.text(0.5, 0.5, title, ha='center', va='center',
                 fontsize=18, fontweight='bold')
    ax_title.axis('off')
    
    # 1. Original Grayscale
    ax1 = fig.add_subplot(gs[1, 0])
    ax1.imshow(original_image, cmap='gray')
    ax1.set_title('Original Grayscale\n(Primary Diagnostic Reference)', 
                 fontsize=11, fontweight='bold', pad=10)
    ax1.axis('off')
    
    # 2. Lung Mask Overlay
    ax2 = fig.add_subplot(gs[1, 1])
    lung_overlay = original_image.copy()
    if len(lung_overlay.shape) == 2:
        lung_overlay = cv2.cvtColor(
            ((lung_overlay / lung_overlay.max()) * 255).astype(np.uint8),
            cv2.COLOR_GRAY2RGB
        )
    # Green overlay for lungs
    mask_colored = np.zeros_like(lung_overlay)
    mask_colored[lung_mask == 1] = [0, 255, 0]
    lung_display = cv2.addWeighted(lung_overlay, 0.7, mask_colored, 0.3, 0)
    ax2.imshow(lung_display)
    ax2.set_title('Lung Segmentation\n(Colorization Region)', 
                 fontsize=11, fontweight='bold', pad=10)
    ax2.axis('off')
    
    # 3. Probability Map
    ax3 = fig.add_subplot(gs[1, 2])
    prob_display = ax3.imshow(probability_map, cmap='jet', vmin=0, vmax=1)
    ax3.set_title('AI Probability Map\n(Risk Estimation)', 
                 fontsize=11, fontweight='bold', pad=10)
    ax3.axis('off')
    cbar3 = plt.colorbar(prob_display, ax=ax3, fraction=0.046, pad=0.04)
    cbar3.set_label('Probability', rotation=270, labelpad=15)
    
    # 4. Colorized Result
    ax4 = fig.add_subplot(gs[1, 3])
    ax4.imshow(colorized_image)
    ax4.set_title('Colorized X-ray\n(Interpretation Aid)', 
                 fontsize=11, fontweight='bold', pad=10)
    ax4.axis('off')
    
    # 5. Color Legend
    ax_legend = fig.add_subplot(gs[2, :3])
    ax_legend.axis('off')
    ax_legend.set_xlim(0, 1)
    ax_legend.set_ylim(0, 1)
    
    # Draw legend title
    ax_legend.text(0.5, 0.85, 'Risk Level Color Legend', 
                  ha='center', va='center', fontsize=13, fontweight='bold')
    
    # Draw color bins horizontally
    num_bins = len(COLOR_BINS)
    bin_width = 0.8 / num_bins
    y_bottom = 0.3
    bar_height = 0.3
    
    for i, bin_info in enumerate(COLOR_BINS):
        x_left = 0.1 + i * bin_width
        
        # Color patch
        rgb_normalized = tuple(c / 255.0 for c in bin_info['rgb'])
        rect = mpatches.Rectangle((x_left, y_bottom), bin_width * 0.95, bar_height,
                                 facecolor=rgb_normalized, edgecolor='black', linewidth=2)
        ax_legend.add_patch(rect)
        
        # Label
        min_p, max_p = bin_info['range']
        label = f"{bin_info['meaning']}\n{min_p:.1f}-{max_p:.1f}"
        ax_legend.text(x_left + bin_width * 0.475, y_bottom - 0.05, label,
                      ha='center', va='top', fontsize=9)
    
    # 6. Disclaimer
    ax_disclaimer = fig.add_subplot(gs[2, 3])
    ax_disclaimer.axis('off')
    ax_disclaimer.text(0.5, 0.5, MEDICAL_DISCLAIMER,
                      ha='center', va='center', fontsize=9,
                      bbox=dict(boxstyle='round', facecolor='yellow', 
                              alpha=0.4, edgecolor='red', linewidth=2),
                      style='italic', wrap=True)
    
    # Save
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    plt.savefig(output_path, dpi=300, bbox_inches='tight', facecolor='white')
    plt.close(fig)
    
    logger.info(f"Full visualization saved to {output_path}")
