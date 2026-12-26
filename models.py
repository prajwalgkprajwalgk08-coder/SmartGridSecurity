from flask_login import UserMixin
from bson.objectid import ObjectId
from datetime import datetime

class User(UserMixin):
    def __init__(self, user_data):
        self.id = str(user_data['_id'])
        self.username = user_data['username']
        self.email = user_data['email']
        self.password = user_data['password']
        self.full_name = user_data.get('full_name', '')
        self.created_at = user_data.get('created_at', datetime.utcnow())
    
    @staticmethod
    def get_by_id(mongo, user_id):
        user_data = mongo.db.users.find_one({'_id': ObjectId(user_id)})
        if user_data:
            return User(user_data)
        return None
    
    @staticmethod
    def get_by_email(mongo, email):
        user_data = mongo.db.users.find_one({'email': email})
        if user_data:
            return User(user_data)
        return None
    
    @staticmethod
    def get_by_username(mongo, username):
        user_data = mongo.db.users.find_one({'username': username})
        if user_data:
            return User(user_data)
        return None
    
    @staticmethod
    def create_user(mongo, username, email, password, full_name):
        user_data = {
            'username': username,
            'email': email,
            'password': password,
            'full_name': full_name,
            'created_at': datetime.utcnow()
        }
        result = mongo.db.users.insert_one(user_data)
        user_data['_id'] = result.inserted_id
        return User(user_data)


class Prediction:
    def __init__(self, prediction_data):
        self.id = str(prediction_data['_id'])
        self.user_id = prediction_data['user_id']
        self.input_data = prediction_data['input_data']
        self.prediction_result = prediction_data['prediction_result']
        self.confidence = prediction_data.get('confidence', 0)
        self.risk_level = prediction_data.get('risk_level', 'Unknown')
        self.created_at = prediction_data.get('created_at', datetime.utcnow())
    
    @staticmethod
    def create_prediction(mongo, user_id, input_data, prediction_result, confidence, risk_level):
        prediction_data = {
            'user_id': user_id,
            'input_data': input_data,
            'prediction_result': prediction_result,
            'confidence': confidence,
            'risk_level': risk_level,
            'created_at': datetime.utcnow()
        }
        result = mongo.db.predictions.insert_one(prediction_data)
        prediction_data['_id'] = result.inserted_id
        return Prediction(prediction_data)
    
    @staticmethod
    def get_by_user(mongo, user_id, limit=50):
        predictions = mongo.db.predictions.find(
            {'user_id': user_id}
        ).sort('created_at', -1).limit(limit)
        return [Prediction(p) for p in predictions]
    
    @staticmethod
    def get_by_id(mongo, prediction_id):
        prediction_data = mongo.db.predictions.find_one({'_id': ObjectId(prediction_id)})
        if prediction_data:
            return Prediction(prediction_data)
        return None