import logging
import os
import random
import sys
import time

from ics_sim.Device import HMI
from Configs import TAG, Controllers


class HMI2(HMI):
    def __init__(self):
        super().__init__('HMI2', TAG.TAG_LIST, Controllers.PLCs)
        # FIX: HMI2 only sends when a person types into its menu, so unattended
        # captures had no HMI2 traffic. By default it now acts as an automatic
        # operator; set ICSSIM_INTERACTIVE=1 to get the original menu back.
        self.auto = os.environ.get('ICSSIM_INTERACTIVE') != '1'

    def _before_start(self):
        HMI._before_start(self)
        if self.auto:
            self._set_clear_scr(False)
            print('HMI2 auto operator started at {}'.format(time.time()), flush=True)

    def _logic(self):
        if self.auto:
            self._auto_operate()
        else:
            HMI._logic(self)

    def _auto_operate(self):
        """Benign operator behaviour: an action every 30-120 s.
        70%: change a setpoint within safe ranges.
        30%: maintenance - switch one actuator to manual OFF for 10-30 s, then back to auto.
        (Manual ON is avoided: it can overflow the tank and break the process.)"""
        time.sleep(random.randint(30, 120))
        try:
            if random.random() < 0.7:
                tag, low, high = random.choice([
                    (TAG.TAG_TANK_LEVEL_MIN, 1.0, 4.5),
                    (TAG.TAG_TANK_LEVEL_MAX, 5.5, 9.0),
                    (TAG.TAG_BOTTLE_LEVEL_MAX, 1.0, 1.9)])
                value = round(random.uniform(low, high), 2)
                self._send(tag, value)
                print('OPERATOR,{},HMI2,{},{}'.format(time.time(), tag, value), flush=True)
            else:
                tag = random.choice([TAG.TAG_TANK_INPUT_VALVE_MODE,
                                     TAG.TAG_TANK_OUTPUT_VALVE_MODE,
                                     TAG.TAG_CONVEYOR_BELT_ENGINE_MODE])
                self._send(tag, 1)   # 1 = manual off
                print('OPERATOR,{},HMI2,{},1'.format(time.time(), tag), flush=True)
                time.sleep(random.randint(10, 30))
                self._send(tag, 3)   # 3 = back to auto
                print('OPERATOR,{},HMI2,{},3'.format(time.time(), tag), flush=True)
        except Exception as e:
            print('OPERATOR-ERROR,{},HMI2,{}'.format(time.time(), e), flush=True)

    def _display(self):
        menu_line = '{}) To change the {} press {} \n'

        menu = '\n'

        menu += self.__get_menu_line(1, 'empty level of tank')
        menu += self.__get_menu_line(2, 'full level of tank')
        menu += self.__get_menu_line(3, 'full level of bottle')
        menu += self.__get_menu_line(4, 'status of tank Input valve')
        menu += self.__get_menu_line(5, 'status of tank output valve')
        menu += self.__get_menu_line(6, 'status of conveyor belt engine')
        self.report(menu)

    def __get_menu_line(self, number, text):
        return '{} To change the {} press {} \n'.format(
            self._make_text(str(number)+')', self.COLOR_BLUE),
            self._make_text(text, self.COLOR_GREEN),
            self._make_text(str(number), self.COLOR_BLUE)
        )

    def _operate(self):
        try:
            choice = self.__get_choice()
            input1, input2 = choice
            if input1 == 1:
                self._send(TAG.TAG_TANK_LEVEL_MIN, input2)

            elif input1 == 2:
                self._send(TAG.TAG_TANK_LEVEL_MAX, input2)

            elif input1 == 3:
                self._send(TAG.TAG_BOTTLE_LEVEL_MAX, input2)

            elif input1 == 4:
                self._send(TAG.TAG_TANK_INPUT_VALVE_MODE, input2)

            elif input1 == 5:
                self._send(TAG.TAG_TANK_OUTPUT_VALVE_MODE, input2)

            elif input1 == 6:
                self._send(TAG.TAG_CONVEYOR_BELT_ENGINE_MODE, input2)

        except ValueError as e:
            self.report(e.__str__())
        except Exception as e:
            self.report('The input is invalid' + e.__str__())

        input('press inter to continue ...')

    def __get_choice(self):
        input1 = int(input('your choice (1 to 6): '))
        if input1 < 1 or input1 > 6:
            raise ValueError('just integer values between 1 and 6 are acceptable')

        if input1 <= 3:
            input2 = float(input('Specify set point (positive real value): '))
            if input2 < 0:
                raise ValueError('Negative numbers are not acceptable.')
        else:
            sub_menu = '\n'
            sub_menu += "1) Send command for manually off\n"
            sub_menu += "2) Send command for manually on\n"
            sub_menu += "3) Send command for auto operation\n"
            self.report(sub_menu)
            input2 = int(input('Command (1 to 3): '))
            if input2 < 1 or input2 > 3:
                raise ValueError('Just 1, 2, and 3 are acceptable for command')

        return input1, input2


if __name__ == '__main__':
    hmi2 = HMI2()
    hmi2.start()