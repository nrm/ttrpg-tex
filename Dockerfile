FROM blang/latex:ubuntu

# Install additional dependencies for Russian language support
RUN apt-get update && apt-get install -y \
    fonts-dejavu \
    fonts-liberation \
    && rm -rf /var/lib/apt/lists/*

# Create working directory
WORKDIR /data
