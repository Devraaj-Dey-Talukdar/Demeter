from monitor import analyze_environment, build_ai_prompt, call_ai


def test_case(name, temperature, humidity, soil_moisture):
    print("\n" + "=" * 55)
    print(name)
    print("=" * 55)

    env = analyze_environment(
        temperature,
        humidity,
        soil_moisture
    )

    print("Environment result:")
    print(env)

    prompt = build_ai_prompt(env)

    print("\nAI response:")
    response = call_ai(prompt)
    print(response)


test_case(
    "Dryish soil",
    temperature=23.7,
    humidity=49.4,
    soil_moisture=29
)

test_case(
    "Moist soil",
    temperature=25.9,
    humidity=43.0,
    soil_moisture=68
)

test_case(
    "Wet soil",
    temperature=26.0,
    humidity=45.0,
    soil_moisture=85
)

test_case(
    "High temperature",
    temperature=36.0,
    humidity=45.0,
    soil_moisture=60
)

test_case(
    "High humidity",
    temperature=26.0,
    humidity=85.0,
    soil_moisture=60
)

test_case(
    "Boundary at 70",
    temperature=26.0,
    humidity=45.0,
    soil_moisture=70
)

test_case(
    "Boundary at 71",
    temperature=26.0,
    humidity=45.0,
    soil_moisture=71
)