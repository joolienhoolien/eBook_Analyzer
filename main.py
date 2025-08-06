import re
from nltk.corpus import stopwords
from nltk.sentiment import SentimentIntensityAnalyzer

def count_chapters(opened_book):
    pattern = re.compile(r'Chapter [0-9]+')
    return len(re.findall(pattern, opened_book))

def get_sentences_with_word(opened_book, word):
    pattern = re.compile(r'[A-Z][^.]*[^a-zA-Z]' + word + r'[^a-zA-Z]+[^.]*.')
    return re.findall(pattern, opened_book)

def create_word_dict(opened_book):
    pattern = re.compile(r'[a-zA-Z]+')
    all_words = re.findall(pattern, opened_book.lower())
    result = {}
    for word in all_words:
        if word in result:
            result[word] += 1
        else:
            result[word] = 1
    return result

def most_k_used_words(opened_book, k):
    result = create_word_dict(opened_book)
    result = sorted(result.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
    return result[0:k]

def most_k_nonstop_used_words(opened_book, k):
    word_dict = create_word_dict(opened_book)
    stop_words = stopwords.words('english')
    result = {}
    for word,count in word_dict.items():
        if word not in stop_words:
            result[word] = count
    result = sorted(result.items(), key=lambda kv: (kv[1], kv[0]), reverse=True)
    return result[0:k]

def most_negative_chapter(opened_book):
    pattern = re.compile(r'Chapter [0-9]+')
    chapters = re.split(pattern, opened_book)[1:]
    analyzer = SentimentIntensityAnalyzer()
    most_negative = "Chapter -1", -1
    for i, chapter in enumerate(chapters):
        chapter_negativity = analyzer.polarity_scores(chapter)["neg"]
        if chapter_negativity > most_negative[1]:
            most_negative = f"Chapter {i+1}", chapter_negativity
    return most_negative[0] if most_negative[1] > -1 else False


def most_positive_chapter(opened_book):
    pattern = re.compile(r'Chapter [0-9]+')
    chapters = re.split(pattern, opened_book)[1:]
    analyzer = SentimentIntensityAnalyzer()
    most_positive = "Chapter -1", -1
    for i, chapter in enumerate(chapters):
        chapter_positivity = analyzer.polarity_scores(chapter)["pos"]
        if chapter_positivity > most_positive[1]:
            most_positive = f"Chapter {i+1}", chapter_positivity
    return most_positive[0] if most_positive[1] > -1 else False

if __name__ == "__main__":
    with open("miracle_in_the_andes.txt", 'r', encoding='utf-8') as file:
        book = file.read()
    num_chapters = count_chapters(book)
    print(num_chapters)
    print(get_sentences_with_word(book, 'there'))
    print(most_k_used_words(book, 10))
    print(most_k_nonstop_used_words(book, 10))
    print(most_negative_chapter(book))
    print(most_positive_chapter(book))
