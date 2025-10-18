# Budget Bite

Budget Bite is a Streamlit application designed to help users find grocery stores based on their preferences. Users can input a grocery item, their zip code or city, and the distance they are willing to travel from home to locate nearby grocery stores.

## Features

- User-friendly interface for entering grocery item, location, and distance.
- Integration with store-finding services to provide accurate results.
- Geocoding utilities to convert addresses into geographic coordinates.

## Installation

To get started with Budget Bite, follow these steps:

1. Clone the repository:
   ```
   git clone <repository-url>
   cd budget-bite
   ```

2. Install the required dependencies:
   ```
   pip install -r requirements.txt
   ```

## Usage

To run the application, execute the following command:
```
streamlit run src/app.py
```

Once the application is running, you can enter your grocery item, location (zip code or city), and distance to find nearby grocery stores.

## Project Structure

```
budget-bite
├── src
│   ├── app.py
│   ├── components
│   │   ├── __init__.py
│   │   └── ui.py
│   ├── services
│   │   └── store_finder.py
│   ├── utils
│   │   └── geocode.py
│   └── config.py
├── tests
│   └── test_app.py
├── requirements.txt
├── pyproject.toml
├── .gitignore
└── README.md
```

## Contributing

Contributions are welcome! Please open an issue or submit a pull request for any enhancements or bug fixes.

## License

This project is licensed under the MIT License. See the LICENSE file for more details.