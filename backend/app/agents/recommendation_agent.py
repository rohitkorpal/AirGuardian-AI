import os
import json
import logging
from typing import Dict, Any
from app.agents.state import AgentState
from dotenv import load_dotenv

load_dotenv()
logger = logging.getLogger("airguardian.agents.recommendation")

GEMINI_API_KEY = os.getenv("GEMINI_API_KEY")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY")

def get_rule_based_fallback_recommendations(state: AgentState) -> Dict[str, Any]:
    """Generates structured advice based on explicit expert rules if LLM is offline."""
    logger.info("Generating rule-based fallback recommendations.")
    
    aqi_data = state.get("aqi_data", {})
    aqi = aqi_data.get("aqi", 285.0)
    risk_score = state.get("risk_score", "High")
    profile = state.get("user_profile") or {}
    
    is_vulnerable = (
        profile.get("is_asthmatic", False) or 
        profile.get("has_copd", False) or 
        profile.get("is_pregnant", False) or 
        profile.get("age", 30) < 5 or 
        profile.get("age", 30) > 65
    )

    # Defaults
    mask = "No mask required under normal conditions."
    outdoor = "Safe to go outdoors."
    commute = "Standard commute is acceptable."
    water = "Maintain regular water intake (2-2.5L)."
    purifier = "Not strictly necessary unless sensitive."
    indoor = "No restrictions on indoor activities."
    summary = "Air quality is good/moderate. Enjoy your day."

    if aqi > 400 or risk_score == "Critical":
        mask = "CRITICAL: Wearing a fitted N99 or double-filtered N95 respirator is mandatory if you step outdoors."
        outdoor = "STRICT AVOIDANCE: Cease all outdoor activities, workouts, and leisure walks immediately."
        commute = "STRICT LIMIT: Avoid commuting unless absolutely essential. Work from home if possible."
        water = "INCREASED: Increase fluid intake to 3-3.5L to assist the upper respiratory tract in clearing particulate load."
        purifier = "MANDATORY: Run HEPA air purifiers at maximum speed in closed rooms."
        indoor = "SAFE ENVIRONMENT: Stick to restful indoor activities. Close all windows/vents."
        summary = f"Air pollution levels are extremely hazardous (AQI {aqi}). Immediate precautions are necessary to protect your lungs, especially given your risk profile."
        
    elif aqi > 300 or risk_score == "High":
        mask = "HIGH ALERT: N95 respirator is strongly recommended for all outdoor durations exceeding 15 minutes."
        outdoor = "LIMIT EXERTION: Avoid cardiovascular activities or heavy lifting outdoors. Stay indoors as much as possible."
        commute = "PREFERENCE: Opt for air-conditioned cars or metros instead of open-air auto-rickshaws or walking."
        water = "ELEVATED: Keep hydrated (2.5-3L) to help flush out deposited throat dust."
        purifier = "RECOMMENDED: Keep indoor air purifiers running on Medium-High settings."
        indoor = "MODERATE: Choose low-impact indoor exercises or stretching. Keep doors shut."
        summary = f"Air quality is classified as very poor (AQI {aqi}). Sensitive individuals and members of the public should strictly limit exposure."

    elif aqi > 150 or risk_score == "Medium":
        mask = "ADVISORY: Standard N95 mask recommended for long outdoor exposures, especially for sensitive groups."
        outdoor = "CAUTION: Reduce prolonged heavy outdoor exertion. Keep outdoor playtime short for children."
        commute = "ADVISORY: Keep vehicle windows rolled up and cabin air recirculation turned on."
        water = "STANDARD+: Keep a water bottle handy and sip frequently."
        purifier = "BENEFICIAL: Run air purifier on low/silent mode in bedrooms."
        indoor = "NO RESTRICTION: Active indoor games, gym sessions, and yoga are highly recommended."
        summary = f"Air quality is unhealthy for sensitive groups (AQI {aqi}). Take moderate precautions during peak hours."
        
    elif aqi > 100:
        mask = "OPTIONAL: Sensitive individuals may consider wearing a mask if experiencing respiratory irritation."
        outdoor = "NORMAL: General public can engage in regular outdoor events. Chronic patients should monitor symptoms."
        commute = "NORMAL: Standard commuting."
        water = "STANDARD: Drink plenty of water (2L+)."
        purifier = "OPTIONAL: Running purifier can benefit children and elderly."
        indoor = "NORMAL: No restrictions."
        summary = f"AQI is moderate ({aqi}). Sensitive people should watch for signs of wheezing or coughing."

    return {
        "risk_score": risk_score,
        "mask_recommendation": mask,
        "outdoor_activity_advice": outdoor,
        "commute_suggestion": commute,
        "water_intake": water,
        "air_purifier_recommendation": purifier,
        "indoor_activity_recommendation": indoor,
        "summary": summary
    }

async def recommendation_agent_node(state: AgentState) -> dict:
    """
    Recommendation Agent compiles RAG documents, user risk level, live AQI,
    and weather into a final structured prompt for the LLM to generate highly personalized advice.
    """
    logger.info("Running Recommendation Agent...")
    
    # Extract states
    aqi_data = state.get("aqi_data", {})
    weather_data = state.get("weather_data", {})
    risk_score = state.get("risk_score", "Low")
    profile = state.get("user_profile") or {}
    search_context = state.get("search_context", [])
    emergency_triggered = state.get("emergency_triggered", False)
    emergency_instructions = state.get("emergency_instructions")
    nearby_hospitals = state.get("nearby_hospitals", [])
    
    # Determine query type
    messages = state.get("messages", [])
    last_msg = ""
    is_general_query = False
    if messages:
        last_msg = messages[-1].content
        keywords = ["recommend", "what should i", "do today", "action plan", "my advice", "risk score", "my risk"]
        if not any(k in last_msg.lower() for k in keywords):
            is_general_query = True

    load_dotenv(override=True)
    gemini_key = os.getenv("GEMINI_API_KEY")
    openai_key = os.getenv("OPENAI_API_KEY")

    # 1. Check if LLM API Keys are present. If not, bypass to expert system fallback
    if not gemini_key and not openai_key:
        recs = get_rule_based_fallback_recommendations(state)
        
        if is_general_query:
            # Retrieve RAG contents locally and compile response
            matched_content = []
            for c in search_context:
                matched_content.append(f"- **{c['title']}** ({c['source_type']}): {c['content']}")
            
            if matched_content:
                final_str = "Based on the retrieved public health records, here is the relevant guidance:\n\n" + "\n\n".join(matched_content)
            else:
                final_str = (
                    f"I couldn't locate specific references for your question. However, based on Delhi's current AQI of **{aqi_data.get('aqi', 285)}** "
                    f"and your evaluated risk level of **{risk_score}**, here is general advice:\n\n"
                    f"- **Summary**: {recs['summary']}\n"
                    f"- **Mask**: {recs['mask_recommendation']}\n"
                    f"- **Outdoors**: {recs['outdoor_activity_advice']}\n"
                )
        else:
            # Create output string for action plan
            final_str = f"### AirGuardian Action Plan (Risk Level: **{risk_score}**)\n\n"
            final_str += f"**Summary**: {recs['summary']}\n\n"
            final_str += f"- **Mask Advice**: {recs['mask_recommendation']}\n"
            final_str += f"- **Outdoor Activities**: {recs['outdoor_activity_advice']}\n"
            final_str += f"- **Commute Advice**: {recs['commute_suggestion']}\n"
            final_str += f"- **Hydration/Water Intake**: {recs['water_intake']}\n"
            final_str += f"- **Air Purifiers**: {recs['air_purifier_recommendation']}\n"
            final_str += f"- **Indoor Activities**: {recs['indoor_activity_recommendation']}\n"
        
        if emergency_triggered and emergency_instructions:
            final_str += f"\n🚨 **EMERGENCY WARNING** 🚨\n{emergency_instructions}\n"
            if nearby_hospitals:
                final_str += "\n**Nearest Emergency Medical Facilities:**\n"
                for hosp in nearby_hospitals:
                    final_str += f"- **{hosp['name']}** ({hosp['distance_km']} km away) - Call: {hosp['contact_number']}. Facilities: {', '.join(hosp['facilities'])}\n"
                    
        return {
            "recommendations": recs,
            "final_response": final_str
        }
        
    # 2. Build detailed context text
    context_str = "\n\n".join([
        f"Document: {c['title']} ({c['source_type']})\nContent: {c['content']}" 
        for c in search_context
    ])
    
    hospitals_str = ""
    if nearby_hospitals:
        hospitals_str = "\n".join([
            f"- {h['name']} ({h['distance_km']} km away) | Contact: {h['contact_number']} | Services: {', '.join(h['facilities'])}"
            for h in nearby_hospitals
        ])

    # Construct prompts based on query type
    if is_general_query:
        prompt = f"""
You are an expert AI Public Health Advisor specializing in air quality and pulmonary health.
Answer the user's question directly, using the retrieved WHO and Delhi GRAP contexts below.
Be concise, medically accurate, and conversational. Do NOT use JSON formatting; write in clean markdown.

USER QUESTION: {last_msg}

HEALTH GUIDELINE CONTEXTS (RAG):
{context_str}

CURRENT CONDITIONS (for context):
- AQI: {aqi_data.get('aqi')}
- Risk Score: {risk_score}
- Emergency Active: {emergency_triggered}
"""
    else:
        prompt = f"""
You are an expert AI Public Health Advisor specializing in air quality and pulmonary health.
Your goal is to formulate a structured, highly personalized action plan for a user in Delhi based on the inputs below.

INPUT DATA:
- Current AQI: {aqi_data.get('aqi')} (PM2.5: {aqi_data.get('pollutants', {}).get('pm25')} ug/m3, PM10: {aqi_data.get('pollutants', {}).get('pm10')} ug/m3)
- Current Weather: {weather_data.get('temp')}C, {weather_data.get('humidity')}% Humidity, Wind Speed: {weather_data.get('wind_speed')} m/s ({weather_data.get('description')})
- User Profile: Age {profile.get('age')}, Gender {profile.get('gender')}, Asthma: {profile.get('is_asthmatic')}, COPD: {profile.get('has_copd')}, Pregnant: {profile.get('is_pregnant')}, Outdoor Activity: {profile.get('outdoor_activity_level')}, Exercise: {profile.get('exercise_habits')}
- Computed Health Risk Level: {risk_score}
- Emergency Active: {emergency_triggered}
- Emergency Instructions: {emergency_instructions}
- Nearest Hospitals (within 10km):
{hospitals_str}

HEALTH GUIDELINE CONTEXTS (RAG):
{context_str}

INSTRUCTIONS:
1. Synthesize this data to produce the final response. 
2. Format the response as a valid JSON object matching the keys below. Do NOT add any surrounding markdown block (like ```json ... ```) other than the clean raw JSON string.

JSON KEYS REQUIRED:
- risk_score: Use "{risk_score}"
- mask_recommendation: Specific advice regarding respirator fits/masks.
- outdoor_activity_advice: Advice on workouts, leisure, and kids playing outdoors.
- commute_suggestion: Safe transit suggestions.
- water_intake: Target water intake and respiratory throat care advice.
- air_purifier_recommendation: HEPA purifier run-times and settings.
- indoor_activity_recommendation: Safe exercise/work suggestions inside.
- summary: A cohesive paragraph summarizing the health action plan.

Ensure your advice is medically accurate, actionable, and reflects the WHO guidelines or Delhi GRAP protocols.
"""
    
    # 3. Call the configured LLM API (Gemini or OpenAI)
    recs = {}
    final_response_str = ""
    
    if gemini_key:
        try:
            import google.generativeai as genai
            genai.configure(api_key=gemini_key)
            model_name = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
            model = genai.GenerativeModel(model_name)
            response = model.generate_content(prompt)
            raw_text = response.text.strip()
            
            if is_general_query:
                final_response_str = raw_text
                recs = get_rule_based_fallback_recommendations(state)
            else:
                # Clean possible markdown wrap
                if raw_text.startswith("```json"):
                    raw_text = raw_text[7:]
                if raw_text.endswith("```"):
                    raw_text = raw_text[:-3]
                recs = json.loads(raw_text.strip())
        except Exception as e:
            logger.warning(f"Gemini generation error: {e}. Trying OpenAI...")
            
    if not recs and not final_response_str and openai_key:
        try:
            from openai import OpenAI
            client = OpenAI(api_key=openai_key)
            response = client.chat.completions.create(
                model="gpt-4o",
                messages=[{"role": "user", "content": prompt}],
                temperature=0.2
            )
            raw_text = response.choices[0].message.content.strip()
            
            if is_general_query:
                final_response_str = raw_text
                recs = get_rule_based_fallback_recommendations(state)
            else:
                if raw_text.startswith("```json"):
                    raw_text = raw_text[7:]
                if raw_text.endswith("```"):
                    raw_text = raw_text[:-3]
                recs = json.loads(raw_text.strip())
        except Exception as e:
            logger.warning(f"OpenAI generation error: {e}. Using rule-based fallback.")

    # Fallback if both LLM calls fail or result in invalid JSON
    if not recs and not final_response_str:
        recs = get_rule_based_fallback_recommendations(state)
        
    if not final_response_str:
        # Render final string for structured action plan
        final_response_str = f"### AirGuardian Action Plan (Risk Level: **{recs.get('risk_score', risk_score)}**)\n\n"
        final_response_str += f"**Summary**: {recs.get('summary')}\n\n"
        final_response_str += f"🔒 **Mask Recommendation**: {recs.get('mask_recommendation')}\n"
        final_response_str += f"🏃‍♂️ **Outdoor Advice**: {recs.get('outdoor_activity_advice')}\n"
        final_response_str += f"🚗 **Commuting**: {recs.get('commute_suggestion')}\n"
        final_response_str += f"💧 **Hydration**: {recs.get('water_intake')}\n"
        final_response_str += f"💨 **Air Purifiers**: {recs.get('air_purifier_recommendation')}\n"
        final_response_str += f"🏠 **Indoor Exercise**: {recs.get('indoor_activity_recommendation')}\n"
        
        if emergency_triggered and emergency_instructions:
            final_response_str += f"\n🚨 **EMERGENCY WARNING** 🚨\n{emergency_instructions}\n"
            if nearby_hospitals:
                final_response_str += "\n**Nearest Emergency Medical Facilities:**\n"
                for hosp in nearby_hospitals:
                    final_response_str += f"- **{hosp['name']}** ({hosp['distance_km']} km away) - Call: {hosp['contact_number']}. Facilities: {', '.join(hosp['facilities'])}\n"

    return {
        "recommendations": recs,
        "final_response": final_response_str
    }
