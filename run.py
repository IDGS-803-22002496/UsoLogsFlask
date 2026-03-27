from project import create_app

app = create_app()

if __name__ == '__main__':
    print("\n=== APLICACIÓN FLASK INICIADA ===\n")
    print("📍 URL: http://localhost:5000")
    print("👤 Usuario: jose@example.com / password")
    print("👤 Admin:   admin@example.com / password")
    print("\n================================\n")
    app.run(debug=True, host='0.0.0.0', port=5000)
