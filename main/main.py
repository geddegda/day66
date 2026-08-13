from flask import Flask, jsonify, render_template, request
from flask_sqlalchemy import SQLAlchemy
from sqlalchemy.orm import DeclarativeBase, Mapped, mapped_column
from sqlalchemy import Integer, String, Boolean, inspect
import random


app = Flask(__name__)

# CREATE DB
class Base(DeclarativeBase):
    pass
# Connect to Database
app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///cafes.db'
db = SQLAlchemy(model_class=Base)
db.init_app(app)


# Cafe TABLE Configuration
class Cafe(db.Model):
    id: Mapped[int] = mapped_column(Integer, primary_key=True)
    name: Mapped[str] = mapped_column(String(250), unique=True, nullable=False)
    map_url: Mapped[str] = mapped_column(String(500), nullable=False)
    img_url: Mapped[str] = mapped_column(String(500), nullable=False)
    location: Mapped[str] = mapped_column(String(250), nullable=False)
    seats: Mapped[str] = mapped_column(String(250), nullable=False)
    has_toilet: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_wifi: Mapped[bool] = mapped_column(Boolean, nullable=False)
    has_sockets: Mapped[bool] = mapped_column(Boolean, nullable=False)
    can_take_calls: Mapped[bool] = mapped_column(Boolean, nullable=False)
    coffee_price: Mapped[str] = mapped_column(String(250), nullable=True)

    def to_dict(self):
        return {column.key: getattr(self, column.key) for column in self.__table__.columns}

    def get_columns(self):
        return self.__table__.columns


with app.app_context():
    db.create_all()


@app.route("/")
def home():
    return render_template("index.html")

@app.route("/random_cafe", methods=['GET'])
def random_cafe():
    count_cafes = db.session.query(Cafe).count()
    random_cafe_number = random.randint(1, count_cafes)
    #print("This is the object type for db.select")
    #print(type(db.select(Cafe).where(Cafe.id == random_cafe_number)))

    cafe = db.session.execute(db.select(Cafe).where(Cafe.id == random_cafe_number)).scalar()
    print(type(cafe.to_dict()))
    print("----")
    print(cafe.__dict__)
    print("----")
    print(cafe.to_dict())
    print("----")
    print(cafe.get_columns())
    
    #cafe = db.session.execute(db.select(Cafe).where(Cafe.id == random_cafe_number)).scalar()
    #print("check here:")
    #print(type(cafe))
    random_cafe = cafe.to_dict() 
#    random_cafe = {
#            'id' : cafe.id, 
#            'name' : cafe.name,
#            'map_url' : cafe.map_url,
#            'img_url' : cafe.img_url,
#            'location' : cafe.location ,
#            'seats' : cafe.seats ,
#            'has_toilet' : cafe.has_toilet ,
#            'has_wifi' : cafe.has_wifi ,
#            'has_sockets' : cafe.has_sockets ,
#            'can_take_calls' : cafe.can_take_calls ,
#            'coffee_price' : cafe.coffee_price ,
#            }
    return jsonify(cafe=random_cafe)

# HTTP GET - Read Record

@app.route("/search", methods=['GET'])
def search():
    location = request.args.get('loc')
    cafes: Sequence[Cafe] = db.session.execute(db.select(Cafe).where(Cafe.location == location)).scalars().all()

    if cafes:
        return jsonify(cafes=[cafe.to_dict() for cafe in cafes])
    else:
        return jsonify(error={"Not Found": "Sorry, we don't have a cafe at that location."})


# HTTP POST - Create Record
@app.route("/add_record", methods=['POST'])
def add_record():
    query_dict = request.args.to_dict()
    print(query_dict)
    #for key, value in query_dict.items():
    #    print(f"key: {key} and value: {value}")
    #cafe = Cafe(name='Dirty coffee', location='Maidenhead')
    cafe = Cafe(**query_dict)
    db.session.add(cafe)
    db.session.commit()
    print(query_dict)
    return jsonify(cafe=query_dict)

# HTTP PUT/PATCH - Update Record

@app.route("/update_price/<int:cafe_id>", methods=['PATCH'])
def update_price(cafe_id):
    query_dict = request.args.to_dict()
    print(query_dict)
    print(cafe_id)

    try:
        cafe = db.get_or_404(Cafe, cafe_id)
    except:
        return jsonify(error="An exception occured, no cafe can be found with this id"), 404
    else:
        print(';;;;')
        print(cafe)
        print(type(cafe))
        cafe.coffee_price = query_dict['price']
        db.session.commit()
        #return f"Cafe's {cafe.id} coffee price updated with new price of {query_dict['price']}"
        return jsonify(success="Successfully updated the price."), 200


# HTTP DELETE - Delete Record
@app.route("/report_closed/<int:cafe_id>", methods=['DELETE'])
def delete_cafe(cafe_id):
    query_dict = request.args.to_dict()
    print(query_dict['api_key'])
    if query_dict and query_dict['api_key'] == 'abc123':
        try:
            cafe = db.get_or_404(Cafe, cafe_id)
        except:
            return jsonify(error="An exception occured, no cafe can be found with this id"), 404
        else:
            db.session.delete(cafe)
            db.session.commit()
            return jsonify(success="Successfully delete the cafe."), 200
    else:
        return jsonify(error={"Not authorised": "Sorry you are not authorised"}), 403

if __name__ == '__main__':
    app.run(debug=True)
