"""
    sh yoki s h: is'hoq, mus'haf
    turlar bo'yicha alohida chiqarish (tuzilishiga ko'ra tur)

"""




import pandas
import matplotlib.pyplot as plt
from sklearn.ensemble import RandomForestClassifier
from sklearn.tree import DecisionTreeClassifier
from sklearn.feature_extraction.text import CountVectorizer
from sklearn.metrics import accuracy_score, confusion_matrix
from sklearn.model_selection import train_test_split
from sklearn.naive_bayes import MultinomialNB
from sklearn.neighbors import KNeighborsClassifier
from sklearn.svm import SVC

# Reading CSV data, it has two columns 'words' and 'poses'
data = pandas.read_csv('uzbek_words.csv')
# print(data.head())
# print(data.info())
# print(data.value_counts())


# Reading data as a list of lists
list_of_words_and_poses = [list(row) for row in data.values]
# print(len(list_of_words_and_poses))  # 83200 elements


# Uzbek part-of-speeches (12)
uzbek_poses = ['Ot', 'Fe’l', 'Sifat', 'Ravish', 'Son', 'Olmosh', 'Bog‘lovchi', 'Ko‘makchi', 'Yuklama', 'Modal', 'Taqlid', 'Undov']

# Deleting those belonging to non-pos areas and those with two pos delete the second
# Split data into elements that has pos and has not pos
have_pos = []
have_not_pos = []
for i in range(len(list_of_words_and_poses)):
    if list_of_words_and_poses[i][1] == list_of_words_and_poses[i][1]:
        pos = list_of_words_and_poses[i][1].split(' ')[0]
        if not pos in uzbek_poses:
            list_of_words_and_poses[i][1] = ''
            have_not_pos.append(list_of_words_and_poses[i])
        else:
            list_of_words_and_poses[i][1] = pos
            have_pos.append(list_of_words_and_poses[i])
    else:
        list_of_words_and_poses[i][1] = ''
        have_not_pos.append(list_of_words_and_poses[i])
# print(len(have_pos))  # 62409 elements have pos
# print(len(have_not_pos))  # 20791 elements have not pos

# Plotting elements with and without pos
# plt.pie([len(have_pos), len(have_not_pos)], labels=[f"So‘z turkumi bor\n{len(have_pos)}", f"So‘z turkumi yo‘q\n{len(have_not_pos)}"], autopct='%1.1f%%')
# plt.title(f"Bazadagi so‘z turkumi mavjud va mavjud bo‘lmagan so‘zlar soni\n Jami: {len(list_of_words_and_poses)}")
# plt.show()


# Printing the number of words in each POS
poses_counts = {}
for pos in uzbek_poses:
    pos_count = 0
    for i in range(len(have_pos)):
        if pos == have_pos[i][1]:
            pos_count += 1
    poses_counts[pos] = pos_count
# print(poses_counts)  # 'Ot': 36142, 'Fe’l': 17271, 'Sifat': 7259, 'Ravish': 837, 'Son': 138, 'Olmosh': 210, 'Bog‘lovchi': 33, 'Ko‘makchi': 57, 'Yuklama': 18, 'Modal': 52, 'Taqlid': 298, 'Undov': 94

# Plotting the number of words in each POS
# name_of_poses = list(poses_counts.keys())
# number_of_poses = list(poses_counts.values())
# plt.bar(name_of_poses, number_of_poses)
# for i in range(len(name_of_poses)):
#     plt.text(i, number_of_poses[i], number_of_poses[i], ha='center')
# plt.title("Bazadagi so‘z turkumlariga mos so‘zlar soni")
# plt.xlabel("So‘z turkumi")
# plt.ylabel("Soni")
# plt.show()


# Splitting the data into train and test set
words = []
poses = []
for word_pos in have_pos:
    words.append(word_pos[0])
    poses.append(word_pos[1])
X_train, X_test, y_train, y_test = train_test_split(words, poses, test_size=0.2, random_state=40)
# print(len(X_train), len(y_train))  # 49927
# print(len(X_test), len(y_test))  # 12482

# Plotting train and test datasets
# plt.pie([len(X_train), len(X_test)], labels=[f"Tajriba uchun\n{len(X_train)}", f"Test uchun\n{len(X_test)}"], autopct='%1.1f%%')
# plt.title(f"So‘z turkumi mavjud so‘zlarni tajriba va test to‘plamlarga ajratish\n Jami: {len(have_pos)}")
# plt.show()


# Transforming words into vectors
cv = CountVectorizer(max_features=1500)
cv.fit(X_train)
X_train_cv = cv.transform(X_train)
X_test_cv = cv.transform(X_test)


# Algorithms
# 1. Naive Bayes
# 2. Decision tree
# 3. Support vector machine
# 4. K-nn
# 5. Random forest


# Naive Bayes
# mnb = MultinomialNB(alpha=0.5)
# mnb.fit(X_train_cv, y_train)
# y_mnb = mnb.predict(X_test_cv)
# print('Naive Bayes Accuracy: ', accuracy_score(y_mnb, y_test))  # 0.5966992469155584


# KNN
# knc = KNeighborsClassifier(n_neighbors=100)
# knc.fit(X_train_cv, y_train)
# y_knc = knc.predict(X_test_cv)
# print('KNeighbors Accuracy_score: ', accuracy_score(y_test, y_knc))  # 0.5838006729690755


# SVM
# svc = SVC(kernel='sigmoid', gamma=1.0)
# svc.fit(X_train_cv, y_train)
# y_svc = svc.predict(X_test_cv)
# print('SVM Accuracy: ', accuracy_score(y_svc, y_test))  # 0.5952571703252684


# Decision tree
# dtc = DecisionTreeClassifier(min_samples_split=7, random_state=252)
# dtc.fit(X_train_cv, y_train)
# y_dtc = dtc.predict(X_test_cv)
# print('Decision Tree Accuracy: ', accuracy_score(y_test, y_dtc))  # 0.5952571703252684


# Random forest
# rfc = RandomForestClassifier(n_estimators=37, random_state=252)
# rfc.fit(X_train_cv, y_train)
# y_rfc = rfc.predict(X_test_cv)
# print('Random Forest Accuracy_score: ', accuracy_score(y_test, y_rfc))  # 0.5944560166639962
