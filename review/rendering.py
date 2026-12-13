import requests
import os
from dotenv import load_dotenv
from flask import Blueprint, render_template, request, session, redirect
from model import save, db,user_fav_movies
from sqlalchemy import func
rendering = Blueprint("rendering", __name__ , template_folder="templates", static_folder="static")

load_dotenv()


@rendering.route("/movies", methods=['POST', 'GET'])
def movies():
    movie_title = request.args.get('q','Toy Story')
    API_KEY = os.getenv("API_KEY")
    response = requests.get(f"https://www.omdbapi.com/?apikey={API_KEY}&s={movie_title}")

    data = response.json()
    movie_list = data.get("Search", [])

    avg_rating = db.session.query(save.movie_id,func.avg(save.Rating)).group_by(save.movie_id).all()

    avg_rating = {m_id: round(avg, 1) for m_id, avg in avg_rating if avg is not None}

    if request.method == 'POST':

        movie_review = request.form.get('rating')
        user_id = session.get('user_id')
        movie_id = request.form.get('movie_id')
        fav_movie = request.form.get('fav_movie')


        
        if movie_review and user_id and movie_id:
            reviewed = save.query.filter_by(user_id=user_id, movie_id=movie_id).all()
            if reviewed:
                return render_template("rendering.html", posts=movie_list, avg_rating=avg_rating, message="you have already posted review on this ")
            else:
                lst = save(Rating=movie_review, user_id=user_id, movie_id=movie_id)
                db.session.add(lst)
                db.session.commit()

        if fav_movie and user_id and movie_id:
           crz = user_fav_movies(movie_id = movie_id, user_id = user_id)
           db.session.add(crz)
           db.session.commit()

        # movie_list = data.get("Search", [])



    return render_template("rendering.html", posts = movie_list , avg_rating = avg_rating)



    

