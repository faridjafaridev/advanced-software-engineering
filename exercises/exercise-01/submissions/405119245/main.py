import text_analyzer


text = input("Enter some text: ")

print(f"Words: {text_analyzer.count_words(text)}")
print(f"Characters: {text_analyzer.count_characters(text)}")
