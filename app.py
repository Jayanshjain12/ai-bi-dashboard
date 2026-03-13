import os

if __name__ == '__main__':
    # Run streamlit via system command to avoid Runtime instance issues
    os.system('streamlit run frontend/app.py')
