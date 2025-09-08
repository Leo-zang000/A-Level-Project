# using this for UI https://www.pythontutorial.net/tkinter/tkinter-window/
# https://www.pythontutorial.net/tkinter/tkinter-object-oriented-window/
# https://www.pythontutorial.net/tkinter/tkinter-toplevel/
# https://www.geeksforgeeks.org/open-a-new-window-with-a-button-in-python-tkinter/
# https://stackoverflow.com/questions/16687124/python-tkinter-disable-the-button-until-all-the-fields-are-filled
# https://www.delftstack.com/howto/python-tkinter/how-to-change-the-tkinter-label-tenonexistent_errort/
# https://www.c-sharpcorner.com/blogs/basics-for-displaying-image-in-tkinter-python
# https://plotly.com/python/static-image-export/
# https://plotly.com/python/line-and-scatter/#scatter-and-line-plots-with-goscatter

import tkinter
from tkinter import ttk
from tkinter import *
import json
import numpy
import csv
import plotly.graph_objects as go
from shapely.geometry import Point
from shapely.geometry.polygon import Polygon
from PIL import Image, ImageTk


def file_opening_error():
    print("error whilst opening file, ending the programme.")
    quit()


def hash_algorithm(password):
    max_chr_val = 126
    min_chr_val = 33
    passlen = len(password)
    passvals = []
    hashvals = []
    hashed = ""
    for i in range(0, passlen):
        passvals.append(int(ord(password[i])))
    for i in range(0, passlen):
        hashvals.append(((passvals[i]+(passvals[passlen-1-i])//2)-i))
    for i in range(0, passlen):
        if hashvals[i] > max_chr_val:
            temp = str(hashvals[i])
            first_half = int(temp[:len(temp) // 2])
            second_half = int(temp[len(temp) // 2:])
            while first_half > max_chr_val:
                first_half_temp = str(first_half)
                first_half = int(first_half_temp[:len(first_half_temp) // 2])
            while first_half < min_chr_val:
                first_half *= 2
            while second_half > max_chr_val:
                second_half_temp = str(second_half)
                second_half = int(second_half_temp[len(second_half_temp) // 2:])
            while second_half < 33:
                second_half *= 2
            hashvals[i] = str(str(chr(first_half))+str(chr(second_half)))
        else:
            hashvals[i] = str(chr(hashvals[i]))
        hashed += str(hashvals[i])
    return hashed


# for visualising points, uses this website https://plotly.com/python/line-and-scatter/ and https://plotly.com/python/static-image-export/
def visual_maker(points, dead_points):
    xalive = []
    yalive = []
    xdead = []
    ydead = []

    for poly_points_count in range(0, len(points)):
        xalive.append(float(str(points[poly_points_count][0])))
        yalive.append(float(str(points[poly_points_count][1])))
    for poly_points_count in range(0, len(dead_points)):
        xdead.append(float(str(dead_points[poly_points_count][0])))
        ydead.append(float(str(dead_points[poly_points_count][1])))

    fig = go.Figure()
    fig.add_trace(go.Scattergl(x=xalive, y=yalive, name="alive", mode="markers", marker={"size": 3, "color": "blue"}))
    fig.add_trace(go.Scattergl(x=xdead, y=ydead, name="killed", mode="markers", marker={"size": 3, "color": "red"}))
    fig.write_image("result.png", width=650, height=600)


# turns the json polygon coordinates for a single polygon into an array
def poly_append(poly, poly_count, data):
    for coordCount in range(0, len(data["features"][poly_count]["geometry"]["coordinates"][0][0])):
        coordstemp = []
        coordstemp.append(data["features"][poly_count]["geometry"]["coordinates"][0][0][coordCount][0])
        coordstemp.append(data["features"][poly_count]["geometry"]["coordinates"][0][0][coordCount][1])
        poly.append(coordstemp)


# forms a rectangle around the polygon using its min/max x/y values
def poly_rectangulate(poly):
    minx = float(poly[0][0])
    maxx = float(poly[0][0])
    miny = float(poly[0][1])
    maxy = float(poly[0][1])

    for i in range(0, len(poly)):
        if poly[i][0] > maxx:
            maxx = poly[i][0]
        if poly[i][0] < minx:
            minx = poly[i][0]
        if poly[i][1] > maxy:
            maxy = poly[i][1]
        if poly[i][1] < miny:
            miny = poly[i][1]

    rect_temp = [[minx, maxy], [maxx, maxy], [maxx, miny], [minx, miny]]
    return rect_temp


# finds area of polygon, algorithm found online https://www.mathopenref.com/coordpolygonarea2.html
def poly_area_calc(polyx, polyy, num_points):
    area = 0
    prev_vertex = num_points - 1
    for i in range(0, num_points):
        area += (polyx[prev_vertex]+polyx[i]) * (polyy[prev_vertex]-polyy[i])
        prev_vertex = i
    return area/2


# adds population to the map, 1 point = 1000 people
def map_populator(poly_count, polygons, data, all_people_points):
    poly_max = 32
    rect_temp = poly_rectangulate(polygons[poly_count])

    # turns the rectangle coordinates into lists to calculate the area with
    rectx = []
    recty = []
    for rectCount in range(0, 4):
        rectx.append(float(rect_temp[rectCount][0]))
        recty.append(float(rect_temp[rectCount][1]))

    # turns the given polygon's coordinates into a set of lists to calculate the area with
    polyx = []
    polyy = []
    for coordCount in range(0, len(polygons[poly_count])):
        polyx.append(float(polygons[poly_count][coordCount][0]))
        polyy.append(float(polygons[poly_count][coordCount][1]))

    poly_area = poly_area_calc(polyx, polyy, len(polyx))
    rect_area = poly_area_calc(rectx, recty, 4)

    # calculate difference multiplier
    pop_scaler = rect_area / poly_area

    area_code = data["features"][poly_count]["properties"]["code"]

    # finds population data from csv file based on area code
    try:
        with open("housing-density-borough.csv") as csvFile:
            csv_reader = csv.reader(csvFile, delimiter=",")
            for row in csv_reader:
                if row[0] == area_code:
                    area_pop_density = float(row[9])
                    break
    except:
        file_opening_error()
    area_area = float(data["features"][poly_count]["properties"]["area_hectares"])
    # converting from hectares to km^2
    area_area *= 0.01

    # multiply population or number of points to be added by the pop_scaler
    area_pop = area_pop_density * area_area
    rect_pop = area_pop * pop_scaler
    rect_pop = round(int(rect_pop), -3)
    number_of_points = rect_pop // 1000

    # create a rectangle of evenly spaced points inside the rectangle, calculated by its population, where each point represents x number of people
    xwidth = rect_temp[1][0] - rect_temp[0][0]
    yheight = rect_temp[0][1] - rect_temp[2][1]

    # divide area of rectangle by number of points, to find the area dedicated to each point
    area_per_point = rect_area / number_of_points
    # find the length and height of each area
    point_width = area_per_point ** 0.5
    points_on_x = int(round(xwidth / point_width, 0))
    points_on_y = int(round(yheight / point_width, 0))
    # find the the lowerleft most point by using the length and height of the point areas

    starting_point = [rect_temp[0][0], rect_temp[2][1]]
    poly_point_holder = []
    tempy = starting_point[1]
    tempx = starting_point[0]
    # increment the coordinate of the points by the length/height, and then add them, repeating by the number of points
    for yPointsCount in range(0, points_on_y):
        for xPointsCount in range(0, points_on_x):
            poly_point_holder.append([tempx, tempy])
            tempx += point_width
        tempx = starting_point[0]
        tempy += point_width


    # cut down the points outside of the polygon that are within the rect
    poly_points = len(poly_point_holder)
    for poly_points_count in range(0, poly_points):
        current_point = Point(poly_point_holder[poly_points_count][0], poly_point_holder[poly_points_count][1])
        current_poly = Polygon(polygons[poly_count])
        if current_poly.contains(current_point):
            all_people_points.append(poly_point_holder[poly_points_count])
    # if polygon counter is below maximum polygon number, increment polygon counter by 1 and call again
    if poly_count < poly_max:
        poly_count += 1
        all_people_points = map_populator(poly_count, polygons, data, all_people_points)
    return all_people_points

# merge sort algorithm from a past paper
def merge(list1, list2):
    list3 = []
    while len(list1) > 0 and len(list2) > 0:
        if list1[0] > list2[0]:
            list3.append(list2[0])
            list2.pop(0)
        else:
            list3.append(list1[0])
            list1.pop(0)
    while len(list1) > 0:
        list3.append(list1[0])
        list1.pop(0)
    while len(list2) > 0:
        list3.append(list2[0])
        list2.pop(0)
    return list3
def merge_sort(list, start, end):
    if start < end:
        mid = (start + end)//2
        list1 = merge_sort(list, start, mid)
        list2 = merge_sort(list, mid + 1,  end)
        return merge(list1, list2)
    else:
        return [list[start]]

# for finding greast common denominator. Uses Stein's Algorithm https://iq.opengenus.org/binary-gcd-algorithm/#:~:text=The%20Binary%20GCD%20algorithm%20or,%2C%20comparisons%2C%20and%20subtraction%20operations.
def greatest_common_denominator(numerator, denominator):
    if numerator == 0:
        return denominator
    if denominator == 0:
        return numerator
    if numerator % 2 == 0 and denominator % 2 == 0:
        return (greatest_common_denominator(numerator/2, denominator/2))*2
    elif numerator % 2 == 0 and denominator % 2 != 0:
        return greatest_common_denominator(numerator/2, denominator)
    elif numerator % 2 != 0 and denominator % 2 == 0:
        return greatest_common_denominator(numerator, denominator/2)
    elif numerator >= denominator:
        return greatest_common_denominator((numerator-denominator)/2, denominator)
    else:
        return greatest_common_denominator(numerator, (denominator-numerator)/2)
# for simplifying fractions
def percentage_to_fraction(percentage):
    numerator = percentage
    denominator = 100
    gdc = greatest_common_denominator(numerator, denominator)
    numerator /= gdc
    denominator /= gdc
    return [numerator, denominator]

# class that stores the map object
class Map():
    def __init__(self):
        # this part builds up the map

        lon_json = 'london_boroughs.json'

        try:
            with open(lon_json) as response:
                self.data = json.load(response)
        except:
            file_opening_error()
        # this section turns the json data into a convenient array of coordinates and polygons
        self.polygons = []

        poly_count = 0
        for poly_count in range(0, len(self.data["features"])):
            poly_temp = []
            poly_append(poly_temp, poly_count, self.data)
            self.polygons.append(poly_temp)
    def map_builder(self):
        # creates the population data
        all_people_points = map_populator(0, self.polygons, self.data, [])
        self.all_people_points = all_people_points

# creating the queue class
# queue class for recent explosions
class Queue:
    def __init__(self):
        self.recents = []
        max_size = 5
        queue_list =["","","","",""]
        self.line_excluder = 1
        head_pointer = 0
        tail_pointer = 4
        items_count = 0
        try:
            #importing the head and tail pointers from the queue
            valid_pointers = False
            f = open("recent_explosions.txt", "r+")
            lines = f.readlines()
            if len(lines) > 2:
                if lines[0] != None and lines[1] != None:
                    if "hp" in lines[0]:
                        head_pointer = int(lines[0].strip("hp\\n"))
                        valid_pointers = True
                    if valid_pointers  and "tp" in lines[1]:
                        tail_pointer = int(lines[1].strip("tp\\n"))
                    else:
                        valid_pointers = False
            if valid_pointers == False:
                print("the file has had an error. Its contents will be cleared")
                f.truncate(0)
            #importing the items in the queue
            line_counter = 0
            for i in range(0,len(lines)):
                if lines[i] != "\n" and line_counter > self.line_excluder:
                    queue_list[line_counter-self.line_excluder-1] = int(lines[i].strip("\\n"))
                    items_count += 1
                elif lines[i] == "\n":
                    line_counter -=1
                line_counter += 1
            f.close()
        except:
            file_opening_error()
        self.queue_list = queue_list
        self.max_size = max_size
        self.head_pointer = head_pointer
        self.tail_pointer = tail_pointer
        self.items_count = items_count
    #these functions check if the tail_pointer and head_pointer are beyond the maximum size before incrementing them
    def tail_limit_checker(self):
        if self.tail_pointer >= self.max_size-1:
            self.tail_pointer = 0
        else:
            self.tail_pointer += 1
    def head_limit_checker(self):
        if self.head_pointer >= self.max_size-1:
            self.head_pointer = 0
        else:
            self.head_pointer += 1
    #removes from queue
    def dequeue(self):
        self.queue_list[self.head_pointer] = ""
        self.head_limit_checker()
    #puts a new value into the queue
    def enqueue(self, item):
        if len(self.queue_list) < self.max_size:
            self.tail_limit_checker()
        if self.items_count >= self.max_size:
            self.tail_limit_checker()
            self.dequeue()
        self.queue_list[self.tail_pointer] = item
    #displays queue
    def display_queue(self, head_pointer_temp, tail_pointer_temp, queue_list_temp):
        empty_count = 0
        going_through_queue = True
        counter = 0
        while going_through_queue and counter < len(queue_list_temp):
            counter += 1
            if head_pointer_temp == tail_pointer_temp:
                going_through_queue = False
            if queue_list_temp[head_pointer_temp] != "" and queue_list_temp[head_pointer_temp] != "\n":
                self.recents.append(queue_list_temp[head_pointer_temp])
            if head_pointer_temp < self.max_size-1:
                head_pointer_temp += 1
            elif head_pointer_temp >= self.max_size-1:
                head_pointer_temp = 0
    #updates the queue file
    def queue_updater(self):
        try:
            f = open("recent_explosions.txt", "w")
            f.write("hp")
            f.close()
            f = open("recent_explosions.txt", "a")
            f.write(str(self.head_pointer))
            f.write("\n")
            f.write("tp")
            f.write(str(self.tail_pointer))
            for i in range(0,len(self.queue_list)):
                f.write("\n")
                f.write(str(self.queue_list[i]))
            f.close()
        except:
            file_opening_error()

# creating the bomb classes
class BombStandard():
    def __init__(self, parameters, population_points):
        self.parameters = parameters
        self.temp_pop = population_points
    def explode(self):
        dead_list = []
        dead_array = []
        half_counter = 2
        quarter_counter = 4
        for pop_count in range(0, len(self.temp_pop)):
            distance_from_mid = ((self.parameters[6][0] - self.temp_pop[pop_count][0]) ** 2 + (
                    self.parameters[6][1] - self.temp_pop[pop_count][1]) ** 2) ** 0.5 / metre_scale
            if distance_from_mid <= self.parameters[0]:
                dead_list.append(pop_count)
                dead_array.append(self.temp_pop[pop_count])
            elif distance_from_mid > self.parameters[0] and distance_from_mid <= self.parameters[1]:
                half_counter -= 1
                if half_counter < 1:
                    dead_list.append(pop_count)
                    dead_array.append(self.temp_pop[pop_count])
                if half_counter <1:
                    half_counter = 2
            elif distance_from_mid > self.parameters[1] and distance_from_mid <= self.parameters[2]:
                quarter_counter -= 1
                if quarter_counter < 1:
                    dead_list.append(pop_count)
                    dead_array.append(self.temp_pop[pop_count])
                if quarter_counter < 1:
                    quarter_counter = 4
        for dead_count in range(0, len(dead_list)):
            self.temp_pop.pop(int(dead_list[dead_count]) - dead_count)
        self.dead_numbers = len(dead_list)*1000
        self.dead_array = dead_array
    def recent_explosions_adder(self):
        queue = Queue()
        queue.enqueue(str(self.dead_numbers))
        queue.queue_updater()
        queue.display_queue(queue.head_pointer, queue.tail_pointer, queue.queue_list)
        self.recent_explosions = queue.recents
class BombMortality2(BombStandard):
    def explode(self):
        dead_list = []
        dead_array = []
        ninety_percent_count = 10
        sixty_percent_count = 5
        thirty_percent_count = 10
        for pop_count in range(0, len(self.temp_pop)):
            distance_from_mid = ((self.parameters[6][0] - self.temp_pop[pop_count][0]) ** 2 + (
                    self.parameters[6][1] - self.temp_pop[pop_count][1]) ** 2) ** 0.5 / metre_scale
            if distance_from_mid <= self.parameters[0]:
                ninety_percent_count -= 1
                if ninety_percent_count < 9:
                    dead_list.append(pop_count)
                    dead_array.append(self.temp_pop[pop_count])
                if ninety_percent_count < 1:
                    ninety_percent_count = 10
            elif distance_from_mid > self.parameters[0] and distance_from_mid <= self.parameters[1]:
                sixty_percent_count -= 1
                if sixty_percent_count < 3:
                    dead_list.append(pop_count)
                    dead_array.append(self.temp_pop[pop_count])
                if sixty_percent_count < 1:
                    sixty_percent_count = 5
            elif distance_from_mid > self.parameters[1] and distance_from_mid <= self.parameters[2]:
                thirty_percent_count -= 1
                if thirty_percent_count < 3:
                    dead_list.append(pop_count)
                    dead_array.append(self.temp_pop[pop_count])
                if thirty_percent_count < 1:
                    thirty_percent_count = 10
        for dead_count in range(0, len(dead_list)):
            self.temp_pop.pop(int(dead_list[dead_count]) - dead_count)
        self.dead_numbers = len(dead_list)*1000
        self.dead_array = dead_array
class BombMortalityCustom(BombStandard):
    def explode(self):
        dead_list = []
        dead_array = []
        inner_mortality_fraction = self.parameters[3]
        middle_mortality_fraction = self.parameters[4]
        outer_mortality_fraction = self.parameters[5]
        mortality1_count = inner_mortality_fraction[1]
        mortality2_count = middle_mortality_fraction[1]
        mortality3_count = outer_mortality_fraction[1]
        for pop_count in range(0, len(self.temp_pop)):
            distance_from_mid = ((self.parameters[6][0] - self.temp_pop[pop_count][0]) ** 2 + (
                    self.parameters[6][1] - self.temp_pop[pop_count][1]) ** 2) ** 0.5 / metre_scale
            if distance_from_mid <= self.parameters[0]:
                mortality1_count -= 1
                if mortality1_count < inner_mortality_fraction[0]:
                    dead_list.append(pop_count)
                    dead_array.append(self.temp_pop[pop_count])
                if mortality1_count < 1:
                    mortality1_count = inner_mortality_fraction[1]
            elif distance_from_mid > self.parameters[0] and distance_from_mid <= self.parameters[1]:
                mortality2_count -= 1
                if mortality2_count < middle_mortality_fraction[0]:
                    dead_list.append(pop_count)
                    dead_array.append(self.temp_pop[pop_count])
                if mortality2_count < 1:
                    mortality2_count = middle_mortality_fraction[1]
            elif distance_from_mid > self.parameters[1] and distance_from_mid <= self.parameters[2]:
                mortality3_count -= 1
                if mortality3_count < outer_mortality_fraction[0]:
                    dead_list.append(pop_count)
                    dead_array.append(self.temp_pop[pop_count])
                if mortality3_count < 1:
                    mortality3_count = outer_mortality_fraction[1]
        for dead_count in range(0, len(dead_list)):
            self.temp_pop.pop(int(dead_list[dead_count]) - dead_count)
        self.dead_numbers = len(dead_list)*1000
        self.dead_array = dead_array
class BombKiloton(BombStandard):
    def explode(self):
        dead_list = []
        dead_array = []
        inner_mortality_fraction = self.parameters[3]
        middle_mortality_fraction = self.parameters[4]
        outer_mortality_fraction = self.parameters[5]
        mortality1_count = inner_mortality_fraction[1]
        mortality2_count = middle_mortality_fraction[1]
        mortality3_count = outer_mortality_fraction[1]
        for pop_count in range(0, len(self.temp_pop)):
            distance_from_mid = ((self.parameters[6][0] - self.temp_pop[pop_count][0]) ** 2 + (
                    self.parameters[6][1] - self.temp_pop[pop_count][1]) ** 2) ** 0.5 / metre_scale
            if distance_from_mid <= self.parameters[0]:
                mortality1_count -= 1
                if mortality1_count < inner_mortality_fraction[0]:
                    dead_list.append(pop_count)
                    dead_array.append(self.temp_pop[pop_count])
                if mortality1_count < 1:
                    mortality1_count = inner_mortality_fraction[1]
            elif distance_from_mid > self.parameters[0] and distance_from_mid <= self.parameters[1]:
                mortality2_count -= 1
                if mortality2_count < middle_mortality_fraction[0]:
                    dead_list.append(pop_count)
                    dead_array.append(self.temp_pop[pop_count])
                if mortality2_count < 1:
                    mortality2_count = middle_mortality_fraction[1]
            elif distance_from_mid > self.parameters[1] and distance_from_mid <= self.parameters[2]:
                mortality3_count -= 1
                if mortality3_count < outer_mortality_fraction[0]:
                    dead_list.append(pop_count)
                    dead_array.append(self.temp_pop[pop_count])
                if mortality3_count < 1:
                    mortality3_count = outer_mortality_fraction[1]
        for dead_count in range(0, len(dead_list)):
            self.temp_pop.pop(int(dead_list[dead_count]) - dead_count)
        self.dead_numbers = len(dead_list)*1000
        self.dead_array = dead_array

# splash screen
class App(tkinter.Tk):
    def __init__(self):
        super().__init__()
        self.title("London Nuclear Casualties Simulation Program")
        self.geometry("500x200")
        self.resizable(False, False)

        image = Image.open("splash.png")
        photo = ImageTk.PhotoImage(image, master=self)
        display = ttk.Label(self, image=photo)
        display.image = photo
        display.grid(column=0, row=0)

        button = ttk.Button(self, text="Press to begin", command=self.to_startup)
        button.grid(column=0, row=1)
        quit_button = ttk.Button(self, text="Quit", command=self.destroy)
        quit_button.grid(column=1, row=2)
    def to_startup(self):
        login_menu = Menu()
        self.destroy()

# user login UI classes
# noinspection PyUnboundLocalVariable,PyUnusedLocal
class Menu(tkinter.Tk):
    def __init__(self):
        super().__init__()
        self.title("London Nuclear Casualties Simulation Program")
        self.geometry("450x200")
        self.resizable(False, False)
        login_label = ttk.Label(self, text="Please log in to the program").grid(column=0, row=0)

        self.userInputted = tkinter.StringVar(self)
        self.passInputted = tkinter.StringVar(self)

        self.userInputted.trace("w", self.button_toggler)
        self.passInputted.trace("w", self.button_toggler)

        label2 = ttk.Label(self, text="Type in your username").grid(column=0, row=2)
        self.username = ttk.Entry(self, textvariable=self.userInputted)
        self.username.grid(column=1, row=2)
        label3 = ttk.Label(self, text="Type in your password").grid(column=0, row=4)
        self.password = ttk.Entry(self, textvariable=self.passInputted)
        self.password.grid(column=1, row=4)

        self.signup_button = ttk.Button(self, text="Sign up", command=self.signup)
        self.signup_button.grid(column=0, row=6)
        self.login_button = ttk.Button(self, text="Log in", command=self.login)
        self.login_button.config(state="disabled")
        self.login_button.grid(column=1, row=6)
        quit_button = ttk.Button(self, text="Quit", command=self.destroy).grid(column=2, row=8)
    def button_toggler(self, *args):
        enable_button = self.userInputted.get() and self.passInputted.get()
        if enable_button:
            self.login_button.config(state="normal")
        else:
            self.login_button.config(state="disabled")
    def signup(self):
        signup_menu = SignupMenu()
        self.destroy()
    def login(self):
        self.user_login()
    def user_login(self):
        password = self.password.get()
        user = self.username.get()
        salt = "4sBaLHF6Qs"
        nonexistent_error = True
        authorised = False
        # check existence of user
        # checking username existence
        try:
            f = open("users.txt", "r")
            passline = 0
            for line in f:
                if line == str(user + "\n"):
                    nonexistent_error = False
                    break
                else:
                    passline += 1
            f.close()
        except:
            file_opening_error()
            # checks password after username
        if nonexistent_error == False:
            authorised = False
            password = str(hash_algorithm(str(salt + password)) + "\n")
            try:
                f = open("passwords.txt", "r")
                # https://www.kite.com/python/answers/how-to-read-specific-lines-of-a-text-file-in-python
                for position, line in enumerate(f):
                    if position in [passline]:
                        if line == password:
                            authorised = True
                f.close()
            except:
                file_opening_error()
            self.to_startup()
        if nonexistent_error and authorised == False:
            invalid_label = ttk.Label(self, text="Invalid user/password, try again").grid(column=0, row=0)
    def to_startup(self):
        option_menu=Options()
        self.destroy()


# noinspection PyNoneFunctionAssignment,PyUnusedLocal
class SignupMenu(Menu):
    def __init__(self):
        super().__init__()
        self.title("London Nuclear Casualties Simulation Program")
        self.geometry("450x200")
        self.resizable(False, False)
        signup_label = ttk.Label(self, text="Please input your signup details").grid(column=0, row=0)

        self.userInputted = tkinter.StringVar(self)
        self.passInputted = tkinter.StringVar(self)

        self.userInputted.trace("w", self.button_toggler)
        self.passInputted.trace("w", self.button_toggler)

        label2 = ttk.Label(self, text="Type in your username").grid(column=0, row=2)
        self.username = ttk.Entry(self, textvariable=self.userInputted)
        self.username.grid(column=1, row=2)
        label3 = ttk.Label(self, text="Type in your password").grid(column=0, row=4)
        self.password = ttk.Entry(self, textvariable=self.passInputted)
        self.password.grid(column=1, row=4)

        self.signup_button = ttk.Button(self, text="Sign up", command=self.signup)
        self.signup_button.config(state="disabled")
        self.signup_button.grid(column=0, row=6)
        self.login_button = ttk.Button(self, text="Log in", command=self.login)
        self.login_button.grid(column=1, row=6)
        quit_button = ttk.Button(self, text="Quit", command=self.destroy).grid(column=2, row=8)
    def button_toggler(self, *args):
        enable_button = self.userInputted.get() and self.passInputted.get()
        if enable_button:
            self.signup_button.config(state="normal")
        else:
            self.signup_button.config(state="disabled")
    def signup(self):
        self.user_login()
    def login(self):
        login_menu = Menu()
        self.destroy()
    def user_login(self):
        password = self.password.get()
        user = self.username.get()
        salt = "4sBaLHF6Qs"
        found = False
        existent_error = True
        # checking username existence
        try:
            f = open("users.txt", "r")
            for line in f:  # I've chosen not to use a dictionary, as it would be slower to run it as a dictionary with the small amount of users
                if line == str(user + "\n"):
                    found = True
                    break
            #checking password after
            if found == False:
                existent_error = False
                password = hash_algorithm(str(salt + password))
                try:
                    f = open("passwords.txt", "a")
                    f.write(str(password + "\n"))
                    f.close()
                except:
                    file_opening_error()
                try:
                    f = open("users.txt", "a")
                    f.write(str(user))
                    f.write("\n")
                    f.close()
                    self.to_startup()
                except:
                    file_opening_error()
            f.close()
        except:
            file_opening_error()
        if found == True:
            user_taken_label = ttk.Label(self, text="Username is already taken, try again").grid(column=0, row=0)
    def to_startup(self):
        start_up = AfterSignup()
        self.destroy()
class AfterSignup(tkinter.Tk):
    def __init__(self):
        super().__init__()
        self.title("London Nuclear Casualties Simulation Program")
        self.geometry("450x200")
        self.resizable(False, False)
        successful_signup_label = ttk.Label(self, text="User created/logged in").grid(column=1, row=0)
        self.start_button = ttk.Button(self, text="Press button to start program", command=self.start_program)
        self.start_button.grid(column=1, row=2)
        quit_button = ttk.Button(self, text="Quit", command=self.destroy)
        quit_button.grid(column=2, row=3)
    def start_program(self):
        option_menu=Options()
        self.destroy()

#setting up interface for simulation
class Options(tkinter.Tk):
    def __init__(self):
       super().__init__()
       self.title("London Nuclear Casualties Simulation Program")
       self.geometry("450x300")
       self.resizable(False, False)
       title_label = ttk.Label(self, text="Please choose your simulation option").grid(column=0, row=0)
       standard_bomb_button = ttk.Button(self, text="Standard Bomb", command=self.choice1)
       standard_bomb_button.grid(column=0, row=1)
       standard_bomb_label = ttk.Label(self, text="Freely customise the radius of the explosion, with fixed mortality rates").grid(column=0, row=2)
       fill_label = ttk.Label(self,text="").grid(column=0, row=3)
       mortality_bomb_button = ttk.Button(self, text="Changed Mortality Bomb", command=self.choice2)
       mortality_bomb_button.grid(column=0, row=4)
       mortality_bomb_label = ttk.Label(self,text="Same option as above, but with different mortality rates").grid(column=0, row=5)
       fill_label = ttk.Label(self, text="").grid(column=0, row=6)
       custom_bomb_button = ttk.Button(self, text="Custom Mortality Bomb", command=self.choice3)
       custom_bomb_button.grid(column=0, row=7)
       custom_bomb_label = ttk.Label(self, text="Fully customisable mortality rates and radii").grid(column=0,row=8)
       fill_label = ttk.Label(self, text="").grid(column=0, row=9)
       yield_bomb_button = ttk.Button(self, text="Yield Input Bomb", command=self.choice4)
       yield_bomb_button.grid(column=0, row=10)
       yield_bomb_label = ttk.Label(self, text="Mortality and radii automatically calculated from bomb's yield").grid(column=0,row=11)
       quit_button = ttk.Button(self, text="Quit", command=self.destroy)
       quit_button.grid(column=1, row=12)
    def choice1(self):
        bomb1 = BombInputs()
        self.destroy()
    def choice2(self):
        bomb1 = BombInputMortality2()
        self.destroy()
    def choice3(self):
        bomb1 = BombInputMortalityCustom()
        self.destroy()
    def choice4(self):
        bomb1 = BombInputYield()
        self.destroy()

#radius/mortality/yield inputs (3 options)
class BombInputs(tkinter.Tk):
    def __init__(self):
        super().__init__()
        self.title("London Nuclear Casualties Simulation Program")
        self.geometry("450x200")
        self.resizable(False, False)

        self.radius1check = tkinter.StringVar(self)
        self.radius2check = tkinter.StringVar(self)
        self.radius3check = tkinter.StringVar(self)

        self.radius1check.trace("w", self.button_toggler)
        self.radius2check.trace("w", self.button_toggler)
        self.radius3check.trace("w", self.button_toggler)

        top_label = ttk.Label(self, text="The radii must increase in value as you go further out").grid(column=0, row=0)

        radius1_label = ttk.Label(self, text="Type in the radius(m) you want for the inner radius").grid(column=0, row=2)
        self.radius1 = ttk.Entry(self, textvariable=self.radius1check)
        self.radius1.grid(column=1, row=2)
        radius2_label = ttk.Label(self, text="Type in the radius(m) you want for the middle radius").grid(column=0, row=3)
        self.radius2 = ttk.Entry(self, textvariable=self.radius2check)
        self.radius2.grid(column=1, row=3)
        radius3_label = ttk.Label(self, text="Type in the radius(m) you want for the outer radius").grid(column=0, row=4)
        self.radius3 = ttk.Entry(self, textvariable=self.radius3check)
        self.radius3.grid(column=1, row=4)

        self.custom_coord_button = ttk.Button(self, text="Custom coordinate", command=self.custom_coord)
        self.custom_coord_button.grid(column=0, row=6)
        self.custom_coord_button.config(state="disabled")
        self.premade_coord_button = ttk.Button(self, text="Premade coordinates", command=self.premade_coord)
        self.premade_coord_button.grid(column=1, row=6)
        self.premade_coord_button.config(state="disabled")
        quit_button = ttk.Button(self, text="Quit", command=self.destroy)
        quit_button.grid(column=1, row=7)
    def button_toggler(self, *args):
        validated = False
        rad1 = str(self.radius1check.get())
        rad2 = str(self.radius2check.get())
        rad3 = str(self.radius3check.get())
        if rad1.isnumeric() and rad2.isnumeric() and rad3.isnumeric():
            if 0 < int(rad1) < int(rad2) < int(rad3):
                validated = True
        enable_button = self.radius1check.get() and self.radius2check.get() and self.radius3check.get() and validated
        if enable_button:
            self.custom_coord_button.config(state="normal")
            self.premade_coord_button.config(state="normal")
        else:
            self.custom_coord_button.config(state="disabled")
            self.premade_coord_button.config(state="disabled")
    def custom_coord(self):
        coordinput = CoordinatesInputs(int(self.radius1.get()), int(self.radius2.get()), int(self.radius3.get()),0,0,0, "standard input")
        self.destroy()
    def premade_coord(self):
        coordinput = CoordinatesPremade(int(self.radius1.get()), int(self.radius2.get()), int(self.radius3.get()),0,0,0, "standard input")
        self.destroy()
class BombInputMortality2(BombInputs):
    def __init__(self):
        super().__init__()
        self.title("London Nuclear Casualties Simulation Program")
        self.geometry("450x200")
        self.resizable(False, False)
        self.radius1check = tkinter.StringVar(self)
        self.radius2check = tkinter.StringVar(self)
        self.radius3check = tkinter.StringVar(self)

        self.radius1check.trace("w", self.button_toggler)
        self.radius2check.trace("w", self.button_toggler)
        self.radius3check.trace("w", self.button_toggler)

        top_label = ttk.Label(self, text="The radii must increase in value as you go further out").grid(column=0, row=0)

        radius1_label = ttk.Label(self, text="Type in the radius(m) you want for the inner radius").grid(column=0, row=2)
        self.radius1 = ttk.Entry(self, textvariable=self.radius1check)
        self.radius1.grid(column=1, row=2)
        radius2_label = ttk.Label(self, text="Type in the radius(m) you want for the middle radius").grid(column=0, row=3)
        self.radius2 = ttk.Entry(self, textvariable=self.radius2check)
        self.radius2.grid(column=1, row=3)
        radius3_label = ttk.Label(self, text="Type in the radius(m) you want for the outer radius").grid(column=0, row=4)
        self.radius3 = ttk.Entry(self, textvariable=self.radius3check)
        self.radius3.grid(column=1, row=4)

        self.custom_coord_button = ttk.Button(self, text="Custom coordinate", command=self.custom_coord)
        self.custom_coord_button.grid(column=0, row=6)
        self.custom_coord_button.config(state="disabled")
        self.premade_coord_button = ttk.Button(self, text="Premade coordinates", command=self.premade_coord)
        self.premade_coord_button.grid(column=1, row=6)
        self.premade_coord_button.config(state="disabled")
        quit_button = ttk.Button(self, text="Quit", command=self.destroy)
        quit_button.grid(column=1, row=7)
    def custom_coord(self):
        coordinput = CoordinatesInputs(int(self.radius1.get()), int(self.radius2.get()), int(self.radius3.get()),0,0,0,"second input")
        self.destroy()
    def premade_coord(self):
        coordinput = CoordinatesPremade(int(self.radius1.get()), int(self.radius2.get()), int(self.radius3.get()),0,0,0, "second input")
        self.destroy()
class BombInputMortalityCustom(tkinter.Tk):
    def __init__(self):
        super().__init__()
        self.title("London Nuclear Casualties Simulation Program")
        self.geometry("500x300")
        self.resizable(False, False)

        self.radius1check = tkinter.StringVar(self)
        self.radius2check = tkinter.StringVar(self)
        self.radius3check = tkinter.StringVar(self)

        self.radius1check.trace("w", self.button_toggler)
        self.radius2check.trace("w", self.button_toggler)
        self.radius3check.trace("w", self.button_toggler)

        top_label = ttk.Label(self, text="The radii must increase in value as you go further out").grid(column=0, row=0)

        radius1_label = ttk.Label(self, text="Type in the radius(m) you want for the inner radius").grid(column=0, row=2)
        self.radius1 = ttk.Entry(self, textvariable=self.radius1check)
        self.radius1.grid(column=1, row=2)
        radius2_label = ttk.Label(self, text="Type in the radius(m) you want for the middle radius").grid(column=0, row=3)
        self.radius2 = ttk.Entry(self, textvariable=self.radius2check)
        self.radius2.grid(column=1, row=3)
        radius3_label = ttk.Label(self, text="Type in the radius(m) you want for the outer radius").grid(column=0, row=4)
        self.radius3 = ttk.Entry(self, textvariable=self.radius3check)
        self.radius3.grid(column=1, row=4)

        self.mortality1check = tkinter.StringVar(self)
        self.mortality2check = tkinter.StringVar(self)
        self.mortality3check = tkinter.StringVar(self)

        self.mortality1check.trace("w", self.button_toggler)
        self.mortality2check.trace("w", self.button_toggler)
        self.mortality3check.trace("w", self.button_toggler)

        top_label = ttk.Label(self, text="The mortality rate must decrease in value as you go further out").grid(column=0, row=5)

        mortality1_label = ttk.Label(self, text="Type in the mortality(%) you want for the inner radius").grid(column=0, row=7)
        self.mortality1 = ttk.Entry(self, textvariable=self.mortality1check)
        self.mortality1.grid(column=1, row=7)
        mortality2_label = ttk.Label(self, text="Type in the mortality(%) you want for the middle radius").grid(column=0, row=8)
        self.mortality2 = ttk.Entry(self, textvariable=self.mortality2check)
        self.mortality2.grid(column=1, row=8)
        mortality2_label = ttk.Label(self, text="Type in the mortality(%) you want for the outer radius").grid(column=0, row=9)
        self.mortality3 = ttk.Entry(self, textvariable=self.mortality3check)
        self.mortality3.grid(column=1, row=9)

        self.custom_coord_button = ttk.Button(self, text="Custom coordinate", command=self.custom_coord)
        self.custom_coord_button.grid(column=0, row=11)
        self.custom_coord_button.config(state="disabled")
        self.premade_coord_button = ttk.Button(self, text="Premade coordinates", command=self.premade_coord)
        self.premade_coord_button.grid(column=1, row=11)
        self.premade_coord_button.config(state="disabled")
        quit_button = ttk.Button(self, text="Quit", command=self.destroy)
        quit_button.grid(column=1, row=12)
    def button_toggler(self, *args):
        validated = False
        rad1 = str(self.radius1check.get())
        rad2 = str(self.radius2check.get())
        rad3 = str(self.radius3check.get())
        mort1 = str(self.mortality1check.get())
        mort2 = str(self.mortality2check.get())
        mort3 = str(self.mortality3check.get())
        if rad1.isnumeric() and rad2.isnumeric() and rad3.isnumeric() and mort1.isnumeric() and mort2.isnumeric() and mort3.isnumeric():
            if 0 < int(rad1) < int(rad2) < int(rad3) and 100 >= int(mort1) > int(mort2) > int(mort3) > 0:
                validated = True
        enable_button = self.radius1check.get() and self.radius2check.get() and self.radius3check.get() and self.mortality1check.get() and self.mortality2check.get()and self.mortality3check.get() and validated
        if enable_button:
            self.custom_coord_button.config(state="normal")
            self.premade_coord_button.config(state="normal")
        else:
            self.custom_coord_button.config(state="disabled")
            self.premade_coord_button.config(state="disabled")
    def custom_coord(self):
        mortality1_fraction = percentage_to_fraction(int(self.mortality1.get()))
        mortality2_fraction = percentage_to_fraction(int(self.mortality2.get()))
        mortality3_fraction = percentage_to_fraction(int(self.mortality3.get()))
        coordinput = CoordinatesInputs(int(self.radius1.get()), int(self.radius2.get()), int(self.radius3.get()), mortality1_fraction, mortality2_fraction, mortality3_fraction, "custom mortality")
        self.destroy()
    def premade_coord(self):
        mortality1_fraction = percentage_to_fraction(int(self.mortality1.get()))
        mortality2_fraction = percentage_to_fraction(int(self.mortality2.get()))
        mortality3_fraction = percentage_to_fraction(int(self.mortality3.get()))
        coordinput = CoordinatesPremade(int(self.radius1.get()), int(self.radius2.get()), int(self.radius3.get()), mortality1_fraction, mortality2_fraction, mortality3_fraction, "custom mortality")
        self.destroy()
class BombInputYield(tkinter.Tk):
    def __init__(self):
        super().__init__()
        self.title("London Nuclear Casualties Simulation Program")
        self.geometry("450x150")
        self.resizable(False, False)

        self.yieldcheck = tkinter.StringVar(self)

        self.yieldcheck.trace("w", self.button_toggler)

        top_label = ttk.Label(self, text="Input the yield you want for the bomb").grid(column=0, row=0)

        yield_prompt_label = ttk.Label(self, text="Type in the yield (kt) for the bomb").grid(column=0, row=2)
        self.bomb_yield = ttk.Entry(self, textvariable=self.yieldcheck)
        self.bomb_yield.grid(column=1, row=2)

        self.custom_coord_button = ttk.Button(self, text="Custom coordinate", command=self.custom_coord)
        self.custom_coord_button.grid(column=0, row=6)
        self.custom_coord_button.config(state="disabled")
        self.premade_coord_button = ttk.Button(self, text="Premade coordinates", command=self.premade_coord)
        self.premade_coord_button.grid(column=1, row=6)
        self.premade_coord_button.config(state="disabled")
        quit_button = ttk.Button(self, text="Quit", command=self.destroy)
        quit_button.grid(column=1, row=7)
    def button_toggler(self, *args):
        bomb_yield = str(self.yieldcheck.get())
        validated = False
        if bomb_yield.isnumeric():
            if 0 < int(bomb_yield):
                validated = True
        enable_button = self.yieldcheck.get() and validated
        if enable_button:
            self.custom_coord_button.config(state="normal")
            self.premade_coord_button.config(state="normal")
        else:
            self.custom_coord_button.config(state="disabled")
            self.premade_coord_button.config(state="disabled")
    def yield_to_radius(self):
        self.radius1 = int((3459.65*numpy.log(0.00537312*(int(self.yieldcheck.get())*1000) + 186.606)-18090.5)/13.75)
        self.radius2 = int((3459.65*numpy.log(0.00537312*(int(self.yieldcheck.get())*1000) + 186.606)-18090.5)/5.5)
        self.radius3 = int(3459.65*numpy.log(0.00537312*(int(self.yieldcheck.get())*1000) + 186.606)-18090.5)
    def custom_coord(self):
        mortality1_fraction = percentage_to_fraction(100)
        mortality2_fraction = percentage_to_fraction(98)
        mortality3_fraction = percentage_to_fraction(50)
        self.yield_to_radius()
        coordinput = CoordinatesInputs(self.radius1, self.radius2, self.radius3, mortality1_fraction, mortality2_fraction, mortality3_fraction, "yield based")
        self.destroy()
    def premade_coord(self):
        mortality1_fraction = percentage_to_fraction(100)
        mortality2_fraction = percentage_to_fraction(98)
        mortality3_fraction = percentage_to_fraction(50)
        self.yield_to_radius()
        coordinput = CoordinatesPremade(self.radius1, self.radius2, self.radius3, mortality1_fraction, mortality2_fraction, mortality3_fraction,"yield based")
        self.destroy()

#coordinates inputs (2 options)
class CoordinatesInputs(tkinter.Tk):
    def __init__(self, radius1, radius2, radius3, mortality1, mortality2, mortality3,bomb_choice):
        super().__init__()

        self.population_points = map.all_people_points

        self.bomb_choice = bomb_choice

        self.parameters = [int(radius1), radius2, radius3, mortality1, mortality2, mortality3]

        self.title("London Nuclear Casualties Simulation Program")
        self.geometry("350x400")
        self.resizable(False, False)

        bomb_max_coordx = map.polygons[0][0][0]
        bomb_max_coordy = map.polygons[0][0][1]
        bomb_min_coordx = map.polygons[0][0][0]
        bomb_min_coordy = map.polygons[0][0][1]

        # finding the maximum/minimum valid coordinate values
        for i in range(0, len(map.polygons)):
            for x in range(0, len(map.polygons[i])):
                if bomb_max_coordx < map.polygons[i][x][0]:
                    bomb_max_coordx = map.polygons[i][x][0]
                if bomb_max_coordy < map.polygons[i][x][1]:
                    bomb_max_coordy = map.polygons[i][x][1]
                if bomb_min_coordx > map.polygons[i][x][0]:
                    bomb_min_coordx = map.polygons[i][x][0]
                if bomb_min_coordx > map.polygons[i][x][1]:
                    bomb_min_coordy = map.polygons[i][x][1]
        self.bomb_max_coordx = bomb_max_coordx
        self.bomb_max_coordy = bomb_max_coordy
        self.bomb_min_coordx = bomb_min_coordx
        self.bomb_min_coordy = bomb_min_coordy

        self.coordxcheck = tkinter.StringVar(self)
        self.coordycheck = tkinter.StringVar(self)

        self.coordxcheck.trace("w", self.button_toggler)
        self.coordycheck.trace("w", self.button_toggler)

        top_label = ttk.Label(self, text="Please input your coordinates").grid(column=0, row=0)

        xrange_string = tkinter.StringVar(self)
        yrange_string = tkinter.StringVar(self)
        xrange_string.set(str("Type in your coordinate x value, must be between \n" + str(self.bomb_min_coordx) + " and " + str(self.bomb_max_coordx)))
        yrange_string.set(str("Type in your coordinate y value, must be between \n" + str(self.bomb_min_coordy) + " and " + str(self.bomb_max_coordy)))

        xcoords_label = tkinter.Label(self, textvariable = xrange_string).grid(column=0, row=1)
        self.coordx = ttk.Entry(self, textvariable=self.coordxcheck)
        self.coordx.grid(column=0, row=3)
        ycoords_label = tkinter.Label(self, textvariable = yrange_string).grid(column=0, row=4)
        self.coordy = ttk.Entry(self, textvariable=self.coordycheck)
        self.coordy.grid(column=0, row=5)

        self.start_button = ttk.Button(self, text="Start Simulation", command=self.start_simulation)
        self.start_button.grid(column=0, row=6)
        self.start_button.config(state="disabled")
        coords_description_label = tkinter.Label(self, text="\n\nThe coordinates are based on"
                                          "\nlines of longitude (x) and latitude (y)."
                                          "\nFor example, the Prime Meridian's longitude"
                                          "\nis 0 and its latitude is 51.478."
                                          "\nIf a coordinate goes west beyond a longitude"
                                          "\nof 0, then the coordinates become negative").grid(column=0, row=7)

        quit_button = ttk.Button(self, text="Quit", command=self.destroy)
        quit_button.grid(column=1, row=8)
    def button_toggler(self, *args):
        validated = False
        coordx = str(self.coordxcheck.get())
        coordy = str(self.coordycheck.get())

        if (coordy.replace(".","")).strip("-").isnumeric() and coordy.replace(".","").isnumeric():
            try:
                if float(coordx) >= self.bomb_min_coordx and float(coordx) <= self.bomb_max_coordx and float(coordy) >= self.bomb_min_coordy and float(coordy) <= self.bomb_max_coordy:
                    validated = True
            except:
                validated = False
        enable_button = self.coordxcheck.get() and self.coordycheck.get() and validated
        if enable_button:
            self.start_button.config(state="normal")
        else:
            self.start_button.config(state="disabled")
    def start_simulation(self):
        self.coordinate = [float(self.coordx.get()), float(self.coordy.get())]
        self.parameters.append(self.coordinate)
        if self.bomb_choice == "standard input":
            bomb1 = BombStandard(self.parameters, self.population_points)
        elif self.bomb_choice == "second input":
            bomb1 = BombMortality2(self.parameters, self.population_points)
        elif self.bomb_choice == "custom mortality":
            bomb1 = BombMortalityCustom(self.parameters, self.population_points)
        else:
            bomb1 = BombKiloton(self.parameters, self.population_points)
        bomb1.explode()
        bomb1.recent_explosions_adder()
        visual_maker(bomb1.temp_pop, bomb1.dead_array)
        final_visual = FinalVisual(bomb1.recent_explosions, bomb1.dead_numbers)
        self.destroy()
class CoordinatesPremade(tkinter.Tk):
    def __init__(self, radius1, radius2, radius3, mortality1, mortality2, mortality3, bomb_choice):
        super().__init__()

        self.bomb_choice = bomb_choice

        self.parameters = [radius1, radius2, radius3, mortality1, mortality2, mortality3]

        self.title("London Nuclear Casualties Simulation Program")
        self.geometry("450x600")
        self.resizable(False, False)

        self.population_points = map.all_people_points

        boroughs_list = []
        for boroughCount in range(0, len(map.data["features"])):
            boroughs_list.append(map.data["features"][boroughCount]["properties"]["name"])
        self.boroughs_list_sorted = merge_sort(boroughs_list, 0, len(boroughs_list)-1)
        boroughs_list_sorted_display = self.boroughs_list_sorted
        self.boroughs_list = boroughs_list
        borough_text = ""
        for i in range(0, len(self.boroughs_list_sorted)):
            borough_text += str(str(i + 1)+":"+str(boroughs_list_sorted_display[i]))
            borough_text += "\n"

        self.boroughCheck = tkinter.StringVar(self)

        self.boroughCheck.trace("w", self.button_toggler)

        top_label = ttk.Label(self, text="Please input the number of the coordinate/borough you want").grid(column=0, row=0)

        borough_choice_label = ttk.Label(self, text="Type in the number corresponding to the borough").grid(column=0, row=1)
        self.boroughs_choice = ttk.Entry(self, textvariable=self.boroughCheck)
        self.boroughs_choice.grid(column=0, row=2)

        borough_options = ttk.Label(self, text=borough_text).grid(column=0, row=3)

        self.start_button = ttk.Button(self, text="Start Simulation", command=self.start_simulation)
        self.start_button.grid(column=0, row=6)
        self.start_button.config(state="disabled")
        quit_button = ttk.Button(self, text="Quit", command=self.destroy)
        quit_button.grid(column=1, row=6)
    def button_toggler(self, *args):
        validated = False
        boroughs_choice = str(self.boroughCheck.get())
        if boroughs_choice.isnumeric():
            if int(boroughs_choice) <= len(self.boroughs_list_sorted) and int(boroughs_choice) > 0:
                validated = True
        enable_button = self.boroughs_choice.get() and validated
        if enable_button:
            self.start_button.config(state="normal")
        else:
            self.start_button.config(state="disabled")
    def start_simulation(self):
        # find centre of the chosen borough
        # find the index of unsorted boroughlist
        # use that index to find the index of the borough polygon
        borough_poly = []
        for i in range(0, len(self.boroughs_list)):
            if str(self.boroughs_list[i]) == str(self.boroughs_list_sorted[int(self.boroughs_choice.get()) - 1]):
                borough_poly = map.polygons[i]
                break
        centre_rect_temp = poly_rectangulate(borough_poly)
        bomb_coordx = float(centre_rect_temp[0][0]) + (float((centre_rect_temp[1][0] - centre_rect_temp[0][0]) / 2))
        bomb_coordy = float(centre_rect_temp[2][1]) + (float((centre_rect_temp[1][1] - centre_rect_temp[2][1]) / 2))
        self.coordinate = [bomb_coordx, bomb_coordy]
        self.parameters.append(self.coordinate)
        if self.bomb_choice == "standard input":
            bomb1 = BombStandard(self.parameters, self.population_points)
        elif self.bomb_choice == "second input":
            bomb1 = BombMortality2(self.parameters, self.population_points)
        elif self.bomb_choice == "custom mortality":
            bomb1 = BombMortalityCustom(self.parameters, self.population_points)
        else:
            bomb1 = BombKiloton(self.parameters, self.population_points)
        bomb1.explode()
        bomb1.recent_explosions_adder()
        visual_maker(bomb1.temp_pop, bomb1.dead_array)
        final_visual = FinalVisual(bomb1.recent_explosions, bomb1.dead_numbers)
        self.destroy()

#final visual interface
class FinalVisual(tkinter.Tk):
    def __init__(self, recent_list, deadnum):
        super().__init__()

        self.title("London Nuclear Casualties Simulation Program")
        self.geometry("1000x750")
        self.resizable(False, False)
        recents = "5 Recent Explosions' deaths: \n"
        for i in range(0, len(recent_list)):
            recents += str(recent_list[i]).strip("[]").strip(",").strip("'")
            recents += " deaths"
            recents += "\n"

        deathtext = str(str(deadnum)+" people have died")

        deathcount = ttk.Label(self, text=deathtext, font=20).grid(column=0, row=0)

        image = Image.open("result.png")
        photo = ImageTk.PhotoImage(image, master=self)
        display = ttk.Label(self, image=photo)
        display.image = photo
        display.grid(column=0, row=1)

        recents_label = ttk.Label(self, text=recents, font=10).grid(column=1, row=1)

        quit_button = ttk.Button(self, text="Quit", command=self.destroy)
        quit_button.grid(column=1, row=2)
        restart = ttk.Button(self, text="New Simulation", command=self.new_sim)
        restart.grid(column=2, row=2)
    def new_sim(self):
        map.map_builder()
        options = Options()
        self.destroy()


#SECTION 1 - CREATING USER AND HASHING
#----------------------------------------------------------------------------------------


#SECTION 2 - BUILDING THE MODEL
#----------------------------------------------------------------------------------------

map = Map()
map.map_builder()

#SECTION 3 - SIMULATING THE NUCLEAR ATTACK(s)
#----------------------------------------------------------------------------------------
#converting from coordinates to metres
metre_scale = 0.00001393168

if __name__ == '__main__':
    app = App()
    app.mainloop()