from rest_framework.exceptions import APIException


class RegraNegocioError(APIException):
    """Violação de regra de negócio (HTTP 400)."""
    status_code = 400
    default_detail = "Operação inválida."
    default_code = "regra_negocio"


class EstadoInvalidoError(APIException):
    """Operação incompatível com o estado atual do registro (HTTP 409)."""
    status_code = 409
    default_detail = "Operação incompatível com o estado atual."
    default_code = "estado_invalido"
