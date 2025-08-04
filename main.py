from app import app

if __name__ == '__main__':
    # This will be executed when running the application
    port = 5000  # Using port 5000 as per Flask guidelines
    app.run(host='0.0.0.0', port=port, debug=True)
