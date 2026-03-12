def calculate_bmr(gender: str, weight_kg: float, height_cm: float, age: int) -> float:
    # 這裡缺乏 age 的資料，我們暫時為了計算先假設一個平均年齡或用帶入的方式，
    # 但在我們 Models 中目前並未包含 age，我們可以修正 Models 或簡單假定年齡來簡化，
    # 根據 Mifflin-St Jeor 公式：
    if gender.lower() == "male":
        return (10 * weight_kg) + (6.25 * height_cm) - (5 * age) + 5
    else:
        return (10 * weight_kg) + (6.25 * height_cm) - (5 * age) - 161

def get_activity_multiplier(activity_level: str) -> float:
    multipliers = {
        "sedentary": 1.2,
        "light": 1.375,
        "moderate": 1.55,
        "active": 1.725,
        "very_active": 1.9
    }
    return multipliers.get(activity_level.lower(), 1.2)

def calculate_tdee(bmr: float, activity_level: str) -> float:
    multiplier = get_activity_multiplier(activity_level)
    return bmr * multiplier

def get_goal_calories(tdee: float, goal: str) -> float:
    # 簡單估算：減重 -20% TDEE，增重 +20% TDEE，維持不變
    if goal == "lose":
        return tdee * 0.8
    elif goal == "gain":
        return tdee * 1.2
    return tdee
