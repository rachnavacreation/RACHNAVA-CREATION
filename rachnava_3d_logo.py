#!/usr/bin/env python3
"""
Generate a 3D logo for Rachnava Creation using matplotlib.
Creates a stylized 3D text logo with gradient colors.
"""

import numpy as np
import matplotlib
matplotlib.use('Agg')  # Non-interactive backend
import matplotlib.pyplot as plt
from mpl_toolkits.mplot3d import Axes3D
from mpl_toolkits.mplot3d.art3d import Poly3DCollection
import os

def create_rachnava_3d_logo(output_path="/sessions/eloquent-stoic-galileo51709c/mnt/outputs/rachnava_logo_3d.png", size=400):
    """
    Create a 3D logo for Rachnava Creation.

    The logo features:
    - Stylized "RACHNAVA" text in 3D
    - Gradient color scheme from warm oranges to deep reds
    - Lighting/shadow effects for depth
    - Decorative elements around the text
    """

    # Create figure
    fig = plt.figure(figsize=(size/100, size/100), dpi=100)
    ax = fig.add_subplot(111, projection='3d')

    # Color palette - warm gradient from orange to deep red
    colors = [
        '#FF6B35',  # bright orange
        '#FF8C42',  # lighter orange
        '#ED8936',  # warm orange
        '#E65100',  # deep orange
        '#BF360C',  # dark orange-red
        '#8B2500',  # very dark red
    ]

    # Create 3D letter shapes using box primitives
    letters_data = create_3d_letters()

    # Position letters horizontally with spacing
    letter_spacing = 12
    start_x = -70
    y_pos = 0

    # Add each letter
    letter_names = ['R', 'A', 'C', 'H', 'N', 'A', 'V', 'A']
    for i, (letter, letter_polygons) in enumerate(zip(letter_names, letters_data)):
        for j, polygon in enumerate(letter_polygons):
            # Ensure polygon is numpy array
            if isinstance(polygon, list):
                polygon = np.array(polygon)

            # Choose color based on letter index and polygon index
            color_idx = (i * 2 + j) % len(colors)
            color = colors[color_idx]

            # Add z-offset for depth variation based on letter and polygon
            z_offset = i * 0.3 + j * 0.15

            # Translate polygon to position and add depth
            translated_polygon = polygon.copy()
            translated_polygon[:, 0] += start_x + (i * letter_spacing)  # x position
            translated_polygon[:, 1] += y_pos  # y position
            translated_polygon[:, 2] += z_offset  # z depth

            # Create the polygon collection
            poly = Poly3DCollection([translated_polygon],
                                   facecolors=color,
                                   edgecolors='white',
                                   linewidths=0.8,
                                   alpha=0.85)
            ax.add_collection3d(poly, zs=np.mean(translated_polygon[:, 2]))

    # Set up the view and limits
    ax.set_xlim([-100, 100])
    ax.set_ylim([-25, 35])
    ax.set_zlim([-8, 45])

    # Remove axes
    ax.set_axis_off()

    # Dark background
    fig.patch.set_facecolor('#0d0d0d')

    # Set viewing angle for good 3D effect
    ax.view_init(elev=35, azim=45)

    # Add decorative elements - small spheres/orbs around the logo
    add_decorative_elements(ax)

    # Add the brand name
    ax.text3D(0, -22, -3, 'RACHNAVA CREATION',
              fontsize=14,
              fontweight='bold',
              color='#FF6B35',
              alpha=0.9)

    # Add decorative line element
    ax.plot([-35, 35], [-12, -12], [25, 25], 'w-', linewidth=1, alpha=0.4, linestyle='--')

    # Adjust aspect ratio for 3D
    ax.set_box_aspect([10, 8, 6])

    # Save the figure with high quality
    plt.tight_layout()
    plt.savefig(output_path,
                dpi=300,
                bbox_inches='tight',
                facecolor='#0d0d0d',
                edgecolor='none',
                pad_inches=0.1)
    plt.close()

    print(f"3D logo saved to: {output_path}")
    return output_path


def create_letter_polygons(letter, size=1, depth=1.5):
    """
    Create 3D polygon data for a single letter using block primitives.
    Returns a list of numpy arrays, each representing a polygon face.
    """
    s = size  # scale factor

    # Letter dimensions
    w = 8 * s  # width
    h = 12 * s  # height
    d = depth  # depth

    polygons = []

    if letter == 'R':
        # Right vertical face (extruded right)
        polygons.append(np.array([
            [0, 0, 0], [w, 0, 0], [w, h, 0], [0, h, 0]
        ]))
        # Top face (extruded upward)
        polygons.append(np.array([
            [0, h, 0], [w, h, 0], [w, h, d], [0, h, d]
        ]))
        # Front face (facing us)
        polygons.append(np.array([
            [0, 0, 0], [w, 0, 0], [w, h, d], [0, h, d]
        ]))
        # Side face (facing left)
        polygons.append(np.array([
            [0, 0, 0], [0, h, 0], [0, h, d], [0, 0, d]
        ]))
        # Back top face
        polygons.append(np.array([
            [0, h, d], [w, h, d], [w, 0, d], [0, 0, d]
        ]))
        # Inner notch face (cutout on front face)
        polygons.append(np.array([
            [w * 0.3, 0, 0], [w, 0, 0], [w, h * 0.5, 0], [w * 0.3, h * 0.5, 0]
        ]))

    elif letter == 'A':
        # Left diagonal side
        polygons.append(np.array([
            [0, 0, 0], [w * 0.5, h, 0], [w, 0, 0]
        ]))
        # Right diagonal side (same geometry, just different winding)
        polygons.append(np.array([
            [0, 0, 0], [w * 0.5, h, 0], [w, 0, 0]
        ]))
        # Base face (bottom)
        polygons.append(np.array([
            [0, 0, 0], [w, 0, 0], [w, 0, d], [0, 0, d]
        ]))
        # Top peak triangle (front)
        polygons.append(np.array([
            [w * 0.5, h, 0], [w, 0, 0], [0, 0, 0]
        ]))
        # Back face triangle
        polygons.append(np.array([
            [0, 0, d], [w, 0, d], [w * 0.5, h, d]
        ]))
        # Front top triangle
        polygons.append(np.array([
            [0, 0, d], [w, 0, d], [w * 0.5, h, d]
        ]))

    elif letter == 'C':
        # Left side vertical face
        polygons.append(np.array([
            [0, 0, 0], [0, h, 0], [0, h, d], [0, 0, d]
        ]))
        # Bottom face (curved bottom suggestion)
        polygons.append(np.array([
            [0, 0, 0], [w * 0.3, 0, 0], [w * 0.3, 0, d], [0, 0, d]
        ]))
        # Right side face (thin cap)
        polygons.append(np.array([
            [w * 0.3, 0, 0], [w * 0.3, h, 0], [w * 0.3, h, d], [w * 0.3, 0, d]
        ]))
        # Top arch face
        polygons.append(np.array([
            [0, h, 0], [w * 0.15, h + 2 * s, 0], [w * 0.3, h, 0]
        ]))
        # Bottom arch underside
        polygons.append(np.array([
            [0, 0, d], [w * 0.15, -h * 0.2 * s, d], [w * 0.3, 0, d]
        ]))

    elif letter == 'H':
        # Left vertical face
        polygons.append(np.array([
            [0, 0, 0], [w, 0, 0], [w, h, 0], [0, h, 0]
        ]))
        # Right vertical face (shifted right)
        polygons.append(np.array([
            [w * 0.7, 0, 0], [w * 0.7 + w * 0.3, 0, 0], [w * 0.7 + w * 0.3, h, 0], [w * 0.7, h, 0]
        ]))
        # Crossbar face
        polygons.append(np.array([
            [w * 0.3, h * 0.3, 0], [w * 0.7, h * 0.3, 0], [w * 0.7, h * 0.3 + h * 0.4, 0], [w * 0.3, h * 0.3 + h * 0.4, 0]
        ]))
        # Horizontal connector bottom
        polygons.append(np.array([
            [w * 0.3, 0, 0], [w * 0.3, h * 0.3, 0], [w * 0.7, h * 0.3, 0], [w * 0.7, 0, 0]
        ]))
        # Horizontal connector top
        polygons.append(np.array([
            [w * 0.3, h * 0.6, 0], [w * 0.3, h, 0], [w * 0.7, h, 0], [w * 0.7, h * 0.6, 0]
        ]))
        # Right vertical depth face
        polygons.append(np.array([
            [w * 0.7, 0, 0], [w * 0.7, h, 0], [w * 0.7, h, d], [w * 0.7, 0, d]
        ]))
        # Right extended vertical depth face
        polygons.append(np.array([
            [w * 0.7 + w * 0.3, 0, 0], [w * 0.7 + w * 0.3, h, 0], [w * 0.7 + w * 0.3, h, d], [w * 0.7 + w * 0.3, 0, d]
        ]))

    elif letter == 'N':
        # Left vertical face
        polygons.append(np.array([
            [0, 0, 0], [w, 0, 0], [w, h, 0], [0, h, 0]
        ]))
        # Right diagonal face (connects top to bottom right)
        polygons.append(np.array([
            [0, 0, 0], [w, 0, 0], [w, h, 0], [0, h, 0], [w, h, d], [w, 0, d]
        ]))
        # Right vertical face (further right)
        polygons.append(np.array([
            [w, 0, 0], [w * 1.3, 0, 0], [w * 1.3, h, 0], [w, h, 0]
        ]))
        # Right depth face
        polygons.append(np.array([
            [w, 0, 0], [w, h, 0], [w, h, d], [w, 0, d]
        ]))
        # Main diagonal depth face
        polygons.append(np.array([
            [w, 0, 0], [w * 1.3, h, 0], [w * 1.3, h, d], [w, 0, d]
        ]))

    elif letter == 'V':
        # Left diagonal face
        polygons.append(np.array([
            [0, 0, 0], [w * 0.6, h, 0], [w, 0, 0]
        ]))
        # Right diagonal face
        polygons.append(np.array([
            [w, 0, 0], [w * 0.6, h, 0], [0, 0, 0]
        ]))
        # Base face
        polygons.append(np.array([
            [0, 0, 0], [w, 0, 0], [w, 0, d], [0, 0, d]
        ]))
        # Top peak triangle (front)
        polygons.append(np.array([
            [w * 0.6, h, 0], [0, 0, 0], [w, 0, 0]
        ]))
        # Back triangular face
        polygons.append(np.array([
            [0, 0, d], [w, 0, d], [w * 0.6, h, d]
        ]))
        # Front top triangle
        polygons.append(np.array([
            [0, 0, d], [w, 0, d], [w * 0.6, h, d]
        ]))

    return polygons


def create_3d_letters():
    """
    Create all letters for RACHNAVA.
    Returns a dict mapping letter names to their polygon lists.
    """
    letters = {}
    for letter in ['R', 'A', 'C', 'H', 'N', 'A', 'V', 'A']:
        letters[letter] = create_letter_polygons(letter, size=1, depth=1.5)
    return letters


def add_decorative_elements(ax):
    """
    Add decorative spherical elements around the 3D logo.
    """
    # Add orbiting spheres for visual interest
    for i in range(6):
        theta = i * np.pi / 3
        phi = np.pi / 4
        r = 15 + i * 3

        x = r * np.sin(phi) * np.cos(theta)
        y = r * np.sin(phi) * np.sin(theta)
        z = r * np.cos(phi)

        # Create sphere using parametric surface
        u, v = np.mgrid[0:2*np.pi:30j, 0:np.pi:15j]
        sphere_x = 4 * np.cos(v) * np.cos(u) + x
        sphere_y = 4 * np.cos(v) * np.sin(u) + y
        sphere_z = 4 * np.sin(v) + z

        # Color based on index - warm palette
        color_idx = i % len(['#FF6B35', '#FF8C42', '#ED8936', '#E65100', '#BF360C', '#8B2500'])
        face_color = '#FF6B35'  # Fallback color

        ax.plot_surface(sphere_x, sphere_y, sphere_z,
                       facecolors=face_color,
                       alpha=0.5,
                       rstride=5, cstride=5,
                       linewidth=0)

    # Add a central glowing sphere
    u, v = np.mgrid[0:2*np.pi:30j, 0:np.pi:15j]
    central_x = 6 * np.cos(v) * np.cos(u)
    central_y = 6 * np.cos(v) * np.sin(u)
    central_z = 6 * np.sin(v)

    ax.plot_surface(central_x, central_y, central_z,
                   facecolors='#FF6B35',
                   alpha=0.3,
                   rstride=5, cstride=5,
                   linewidth=0)


# Color palette accessible in add_decorative_elements
colors = [
    '#FF6B35',
    '#FF8C42',
    '#ED8936',
    '#E65100',
    '#BF360C',
    '#8B2500',
]

if __name__ == "__main__":
    output_file = create_rachnava_3d_logo()
    print(f"Success! Logo generated at: {output_file}")
    # Verify file exists
    if os.path.exists(output_file):
        file_size = os.path.getsize(output_file)
        print(f"File size: {file_size:,} bytes")
