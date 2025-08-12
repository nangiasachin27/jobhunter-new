from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

def match_jobs_tfidf(resume_text, jobs, threshold=0.6):
    if not jobs:
        return []
    corpus = [resume_text] + [ (j.get('title','') or '') + ' ' + (j.get('summary','') or '') for j in jobs ]
    vectorizer = TfidfVectorizer(stop_words='english')
    tfidf = vectorizer.fit_transform(corpus)
    resume_vec = tfidf[0:1]
    matches = []
    for i, job in enumerate(jobs, start=1):
        job_vec = tfidf[i:i+1]
        score = float(cosine_similarity(resume_vec, job_vec)[0][0])
        if score >= threshold:
            job['match_score'] = round(score,3)
            matches.append(job)
    return matches
