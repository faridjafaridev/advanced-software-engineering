from passguard import validate

for password in ["Ab1!", "Password1!", "Blue-Tiger-42x"]:
    result = validate(password)
    print(password, result.score, result.level.value, result.problems)
