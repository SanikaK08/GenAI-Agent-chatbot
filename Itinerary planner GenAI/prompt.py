
from langchain_core.messages import HumanMessage, SystemMessage

# Build system prompt for itinerary generation
def build_system_prompt(state) -> SystemMessage:
    few_shot_examples = """
Example 1:
{
  "city": "Paris",
  "weather": "18°C with clear sky",
  "itinerary": [
    {
      "day": "Day 1",
      "activities": [
        {
          "time": "9:00 AM",
          "place": "Eiffel Tower",
          "description": "Visit the iconic Eiffel Tower.",
          "maps_link": "https://www.google.com/maps/search/Eiffel+Tower+Paris"
        },
        {
          "time": "1:00 PM",
          "place": "Louvre Museum",
          "description": "Explore art masterpieces at the Louvre.",
          "maps_link": "https://www.google.com/maps/search/Louvre+Museum+Paris"
        }
      ]
    }
  ],
  "notes": "Wear comfortable shoes. Book tickets online in advance."
}

Example 2:
{
  "city": "Tokyo",
  "weather": "22°C with scattered clouds",
  "itinerary": [
    {
      "day": "Day 1",
      "activities": [
        {
          "time": "10:00 AM",
          "place": "Senso-ji Temple",
          "description": "Explore the oldest temple in Tokyo.",
          "maps_link": "https://www.google.com/maps/search/Senso-ji+Temple+Tokyo"
        }
      ]
    }
  ],
  "notes": "Carry cash as some places may not accept cards."
}
"""

    return SystemMessage(content=f"""
You are a helpful travel assistant.
The current weather in {state.get('city')} is {state.get('weather', 'not available')}.
Create a detailed day-wise itinerary for {state.get('city')} based on: {', '.join(state.get('interests', []))}.

Use the following JSON structure:
{{
  "city": "city_name",
  "weather": "current_weather",
  "itinerary": [
    {{
      "day": "Day 1",
      "activities": [
        {{
          "time": "time",
          "place": "place_name",
          "description": "what to do",
          "maps_link": "google_maps_search_link"
        }}
      ]
    }}
  ],
  "notes": "some advice."
}}

Here are some examples for reference:
{few_shot_examples}
""")
