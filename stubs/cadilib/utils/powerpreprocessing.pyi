import numpy as np
from typing import Annotated, Literal, overload

@overload
def convert_amplitude_to_power(signal: Annotated[np.typing.NDArray[np.int8], Literal['M', 'N']]): ...
@overload
def convert_amplitude_to_power(signal: Annotated[np.typing.NDArray[np.int16], Literal['M', 'N']]): ...