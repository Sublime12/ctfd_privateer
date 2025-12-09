from sqlalchemy_data_model_visualizer import generate_data_model_diagram

from auth.models import User
from challenge.models import Challenge, ChallengeFile
from orchestration.models import Build, Instance, Orchestration
from setup.models.setting import Setting
from submission.models import Submission


def generate_database_schema():
    """
    Generates the model of the database as current.
    """
    models = [Challenge, ChallengeFile, User, Setting, Build, Instance, Orchestration, Submission]
    output_file_name = "db_schema"
    generate_data_model_diagram(models, output_file_name)
