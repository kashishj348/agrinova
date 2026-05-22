import os

class FeatureMapper:
    """
    Beginner-friendly, modular utility to map descriptive farm features into 
    scientific chemical soil values (N, P, K, pH, rainfall) for AI crop recommendation models.
    """

    # Baseline NPK & pH characteristics for major soil categories
    SOIL_BASELINES = {
        'alluvial': {'N': 90, 'P': 55, 'K': 50, 'ph': 6.8, 'base_rainfall': 140.0},
        'black':    {'N': 105, 'P': 45, 'K': 40, 'ph': 7.3, 'base_rainfall': 110.0},
        'clayey':   {'N': 75, 'P': 50, 'K': 75, 'ph': 7.0, 'base_rainfall': 160.0},
        'red':      {'N': 40, 'P': 65, 'K': 80, 'ph': 6.0, 'base_rainfall': 90.0},
        'sandy':    {'N': 30, 'P': 25, 'K': 35, 'ph': 5.8, 'base_rainfall': 60.0},
        'loamy':    {'N': 80, 'P': 45, 'K': 45, 'ph': 6.5, 'base_rainfall': 120.0}
    }

    # Traditional agricultural crop-to-season mappings
    CROP_SEASONS = {
        'rice': 'Kharif',
        'maize': 'Kharif',
        'chickpea': 'Rabi',
        'cotton': 'Kharif',
        'watermelon': 'Zaid (Summer)',
        'mango': 'Zaid (Summer)',
        'grapes': 'Rabi',
        'coffee': 'Kharif',
        'wheat': 'Rabi',
        'barley': 'Rabi',
        'tomato': 'Rabi',
        'potatoes': 'Rabi',
        'blueberries': 'Zaid (Summer)',
        'alfalfa': 'Rabi',
        'groundnuts': 'Kharif'
    }

    @classmethod
    def get_season(cls, crop_name: str) -> str:
        """
        Maps a crop to its traditional agricultural season.
        
        :param crop_name: str representing the name of the crop
        :return: str agricultural season ('Kharif', 'Rabi', 'Zaid (Summer)')
        """
        crop_key = str(crop_name).strip().lower()
        return cls.CROP_SEASONS.get(crop_key, 'Kharif')  # Fallback to Kharif


    @classmethod
    def map_inputs(
        cls, 
        soil_type: str, 
        water_retention: str, 
        previous_yield: str, 
        temperature: float, 
        humidity: float
    ) -> dict:
        """
        Maps qualitative soil descriptions and environmental values into scientific metrics.

        :param soil_type: str ('alluvial', 'black', 'clayey', 'red', 'sandy', 'loamy')
        :param water_retention: str ('low', 'medium', 'high') or scale numeric
        :param previous_yield: str ('low', 'medium', 'high') or scale numeric
        :param temperature: float temperature in °C
        :param humidity: float humidity in %
        :return: dict containing mapped N, P, K, ph, and estimated rainfall
        """
        # 1. Normalize categorical input values for safety
        soil_key = str(soil_type).strip().lower()
        retention_key = str(water_retention).strip().lower()
        yield_key = str(previous_yield).strip().lower()

        # Fallback to 'loamy' (balanced average) if soil type is unrecognized
        baseline = cls.SOIL_BASELINES.get(soil_key, cls.SOIL_BASELINES['loamy'])

        # Create copies of base parameters to adjust
        n = float(baseline['N'])
        p = float(baseline['P'])
        k = float(baseline['K'])
        ph = float(baseline['ph'])
        
        # Estimate apparent soil moisture/effective rainfall based on climate
        # We start with the soil type's average rainfall and adjust for climate
        temp_factor = 1.1 if float(temperature) > 30 else (0.9 if float(temperature) < 18 else 1.0)
        hum_factor = 1.2 if float(humidity) > 75 else (0.8 if float(humidity) < 40 else 1.0)
        estimated_rainfall = baseline['base_rainfall'] * temp_factor * hum_factor

        # 2. Apply Water Retention adjustment logic
        # High water retention holds more moisture (increases effective rainfall, slightly lowers pH due to organic decomposition)
        # Low water retention drains fast (decreases effective rainfall, slightly increases pH due to aeration)
        if retention_key == 'high' or retention_key == '3' or retention_key == '5':
            estimated_rainfall *= 1.25
            ph -= 0.2
        elif retention_key == 'low' or retention_key == '1':
            estimated_rainfall *= 0.75
            ph += 0.1

        # 3. Apply Previous Yield adjustment logic
        # Higher previous yields draw heavy nutrients out of the soil (depletion logic)
        # Lower previous yields suggest fallow/rested soil which has preserved nutrient levels
        if yield_key == 'high' or yield_key == '3' or yield_key == '5':
            # High yield = high extraction = lower remaining nutrients (-20%)
            n *= 0.80
            p *= 0.85
            k *= 0.85
        elif yield_key == 'low' or yield_key == '1':
            # Low yield / rested field = rich replenishment (+15%)
            n *= 1.15
            p *= 1.10
            k *= 1.10

        # Ensure values stay within realistic agricultural bounds
        n = max(5.0, min(140.0, round(n, 1)))
        p = max(5.0, min(140.0, round(p, 1)))
        k = max(5.0, min(205.0, round(k, 1)))
        ph = max(3.5, min(9.5, round(ph, 2)))
        estimated_rainfall = max(20.0, min(300.0, round(estimated_rainfall, 2)))

        return {
            'N': n,
            'P': p,
            'K': k,
            'ph': ph,
            'rainfall': estimated_rainfall,
            'temperature': round(float(temperature), 2),
            'humidity': round(float(humidity), 2)
        }
