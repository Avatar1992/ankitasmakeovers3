#!/bin/bash

# Create images directory
mkdir -p static/images

echo "🎨 Downloading high-quality makeup images..."

# Banner image
curl -L -o static/images/banner.jpg "https://images.unsplash.com/photo-1605521912615-7c7a3bda6a5a?ixlib=rb-4.0.3&auto=format&fit=crop&w=1600&q=80"

# About section image
curl -L -o static/images/about.jpg "https://images.unsplash.com/photo-1522335789203-aabd1fc54bc9?ixlib=rb-4.0.3&auto=format&fit=crop&w=1200&q=80"

# Gallery images
curl -L -o static/images/bridal1.jpg "https://images.unsplash.com/photo-1529626455594-4ff0802cfb7e?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80"
curl -L -o static/images/bridal2.jpg "https://images.unsplash.com/photo-1562322140-8baeececf3df?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80"
curl -L -o static/images/party1.jpg "https://images.unsplash.com/photo-1503341455253-b2e723bb3dbb?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80"
curl -L -o static/images/party2.jpg "https://images.unsplash.com/photo-1582015752624-3e682ae9f1a6?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80"
curl -L -o static/images/shoot1.jpg "https://images.unsplash.com/photo-1506869640319-fe1a24fd76dc?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80"
curl -L -o static/images/shoot2.jpg "https://images.unsplash.com/photo-1620927943124-6f0f78c14677?ixlib=rb-4.0.3&auto=format&fit=crop&w=800&q=80"

echo "✅ All images downloaded successfully into static/images/"

