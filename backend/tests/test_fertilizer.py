# from pytest import fixture, raises

# from app import db, error, models, util


# @fixture(scope="session")
# def get_plant_model():
#     _db = db.SessionLocal()
#     yield _db.query(models.Plant).first()


# @fixture(scope="session")
# def get_fertilizer_calculation_model():
#     _db = db.SessionLocal()
#     yield _db.query(models.FertilizerCalculation).first()


# def test_fixture_plant_data(get_plant_model):
#     assert type(get_plant_model) == models.Plant


# def test_get_product_kg_value_200_422(get_plant_model):
#     # Testando intervalo válido para fósforo
#     responsePA = util.get_product_kg_value(get_plant_model, 6, "P")
#     assert type(responsePA) == int
#     responsePB = util.get_product_kg_value(get_plant_model, 8, "P")
#     assert type(responsePB) == int
#     responsePC = util.get_product_kg_value(get_plant_model, 19, "P")
#     assert type(responsePC) == int

#     # Testando intervalo válido para potássio
#     responseKA = util.get_product_kg_value(get_plant_model, 0.08, "K")
#     assert type(responseKA) == int
#     responseKB = util.get_product_kg_value(get_plant_model, 0.17, "K")
#     assert type(responseKB) == int
#     responseKC = util.get_product_kg_value(get_plant_model, 0.39, "K")
#     assert type(responseKC) == int

#     # Testando intervalo inválido para fósforo
#     with raises(error.CustomException) as exc_info:
#         util.get_product_kg_value(get_plant_model, 99, "P")
#     assert exc_info.type is error.CustomException

#     # Testando intervalo inválido para potássio
#     with raises(error.CustomException) as exc_info:
#         util.get_product_kg_value(get_plant_model, 99, "K")
#     assert exc_info.type is error.CustomException

#     # Testando tipo inválido de produto
#     with raises(error.CustomException) as exc_info:
#         util.get_product_kg_value(get_plant_model, 10, "N")
#     assert exc_info.type is error.CustomException


# def test_cal_complete_cicle(get_fertilizer_calculation_model):
#     response = util.calc_complete_cicle(get_fertilizer_calculation_model)
#     assert type(response) == dict
