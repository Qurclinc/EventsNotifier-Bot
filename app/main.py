from core.config import settings

def main():
    print(settings.IS_PRODUCTION)
    print(settings.POSTGRES_URI)
    
if __name__ == "__main__":
    main()