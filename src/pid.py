def clamp(value, low, high):
    return max(low, min(high, value))


class PID:

    def __init__(self, kp, ki, kd, out_limit=None, integral_limit=1.0):
        self.kp, self.ki, self.kd = kp, ki, kd
        self.out_limit = out_limit
        self.integral_limit = integral_limit
        self._integral = 0.0
        self._prev_error = 0.0

    def reset(self):
        self._integral = 0.0
        self._prev_error = 0.0

    def update(self, error, dt):
        if dt <= 0:
            return 0.0
        self._integral = clamp(
            self._integral + error * dt,
            -self.integral_limit, self.integral_limit)
        derivative = (error - self._prev_error) / dt
        self._prev_error = error
        output = (self.kp * error
                  + self.ki * self._integral
                  + self.kd * derivative)
        if self.out_limit is not None:
            output = clamp(output, -self.out_limit, self.out_limit)
        return output
