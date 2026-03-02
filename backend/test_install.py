print("🔍 Vérification des installations EarlyDrop AI")
print("=" * 40)

libs = [
    ("fastapi", "FastAPI"),
    ("sqlalchemy", "SQLAlchemy"),
    ("jose", "Python-JOSE"),
    ("passlib", "Passlib"),
    ("sklearn", "Scikit-learn"),
    ("pandas", "Pandas"),
    ("numpy", "NumPy"),
    ("joblib", "Joblib"),
    ("dotenv", "Python-dotenv")
]

for lib, name in libs:
    try:
        module = __import__(lib)
        version = getattr(module, "__version__", "✓")
        print(f"✅ {name}: {version}")
    except:
        print(f"❌ {name}: NON INSTALLÉ")

print("=" * 40)