class RecommendationService:
    """
    Service class handling the core business logic for agricultural recommendations.
    This acts as a placeholder where machine learning models or rule engines will be integrated.
    """
    
    @staticmethod
    def get_crop_recommendation(soil_data):
        """
        Generate a crop recommendation based on input soil parameters.
        Currently uses simple rule-based logic as a placeholder.
        
        :param soil_data: dict containing validated ph, nitrogen, phosphorus, potassium, moisture
        :return: dict recommendation containing recommended crop, soil analysis, and tips
        """
        ph = float(soil_data['ph'])
        moisture = float(soil_data['moisture'])
        nitrogen = float(soil_data['nitrogen'])
        
        # Rule-based logic placeholder for recommendation
        if ph < 5.5:
            # Acidic soil
            if moisture > 60:
                recommended_crop = "Blueberries"
                tips = ["Apply lime if you want to increase pH.", "Ensure adequate drainage."]
            else:
                recommended_crop = "Potatoes"
                tips = ["Potatoes thrive in slightly acidic soils.", "Monitor moisture levels."]
        elif ph > 7.5:
            # Alkaline soil
            if nitrogen < 30:
                recommended_crop = "Barley"
                tips = ["Add nitrogen-rich organic fertilizers.", "Consider adding sulfur to lower pH."]
            else:
                recommended_crop = "Alfalfa"
                tips = ["Excellent for nitrogen fixation.", "Requires well-draining soil."]
        else:
            # Neutral / Optimal soil
            if moisture > 50:
                recommended_crop = "Rice"
                tips = ["Perfect moisture conditions for wet cultivation.", "Keep nutrients balanced."]
            else:
                recommended_crop = "Tomato"
                tips = ["Optimal pH range for tomato cultivation.", "Provide consistent watering."]
                
        return {
            "recommended_crop": recommended_crop,
            "soil_analysis": {
                "ph_class": "Acidic" if ph < 5.5 else ("Alkaline" if ph > 7.5 else "Optimal"),
                "moisture_status": "High" if moisture > 60 else ("Low" if moisture < 30 else "Optimal")
            },
            "tips": tips
        }
