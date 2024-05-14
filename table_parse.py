import openpyxl
import datetime


YELLOW = 'FFFFFF00'
RED = 'FFFF0000'
GREEN = 'FF92D050'
DELTA_LINE = 3
DELTA_COLUMN = 1
LINES = 22

OPERATION_SEARCH = 333
OPERATION_CLOSE = 444
DELIMITER = '::'


def get_date(sheet, position):
    day, month, year = sheet['B1'].value.split(' - ')[0].split('.')
    start_date = datetime.datetime(year=int(year), month=int(month), day=int(day))

    result = start_date + datetime.timedelta(days=position)

    result = result.strftime("%d.%m")

    return str(result)


def close_date(sheet, date, time, color=RED):
    print("in close_date")
    print(date, time)
    start_date = datetime.datetime.strptime(get_date(sheet, 0), "%d.%m")
    end_date = datetime.datetime.strptime(date, "%d.%m")

    delta = end_date - start_date
    delta = delta.days

    column = DELTA_COLUMN + delta
    time = datetime.datetime.strptime(time, "%H.%M")
    line = 0
    for i in range(DELTA_LINE, LINES + DELTA_LINE + 1):
        if str(sheet['A' + str(i)].value.strftime("%H.%M")) == str(time.strftime("%H.%M")):
            line = i
            break

    print(line, column)
    columns = list(sheet.columns)
    if columns[column][line - 1].fill.start_color.rgb == RED:
        print("chosen date is already RED")
        return 0
    columns[column][line - 1].fill = openpyxl.styles.PatternFill(patternType='solid', fgColor=color)
    print("succesfuly closed" if color == RED else "this one is GREEN")
    return 1


def parse_data(sheet):

    result = dict()

    columns = list(sheet.columns)

    column_counter = DELTA_COLUMN - 1

    for column in columns[DELTA_COLUMN::]:
        current_date = get_date(sheet, column_counter)

        for cell in range(DELTA_LINE, DELTA_LINE + LINES + 1):
            if column[cell].fill.start_color.rgb == GREEN:
                if current_date not in result.keys():
                    result[current_date] = [str(columns[0][cell].value.strftime("%H.%M"))]
                else:
                    result[current_date].append(str(columns[0][cell].value.strftime("%H.%M")))
        column_counter += 1

    return result


def run_operation(operation=0, data="", color=RED):
    # Открываем таблицу с расписанием
    workbook = openpyxl.load_workbook('asos.xlsx')

    # Получить активный лист
    sheet = workbook.active

    # TODO: make actual data (no appointments in the past)

    if operation == OPERATION_SEARCH:
        return parse_data(sheet)

    elif operation == OPERATION_CLOSE:
        date, time = data.split(DELIMITER)
        result = close_date(sheet, date, time, color)
        workbook.save("asos.xlsx")
        print("saved")
        return result

    else:
        return 0

