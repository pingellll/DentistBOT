

def search_recordings(path, id):
    result = list()

    with open(path) as f:
        line = f.readline()
        while line != "":
            if line.split()[0] == str(id):
                try:
                    id, phone, fname, mname, lname, date, time = line.split()
                except ValueError:
                    id, phone, fname, mname, date, time = line.split()
                    lname = ""

                result.append(fname + " " + mname + " " + lname + " " + date + " " + time)
            line = f.readline()

    return result


class UserClass:
    def __init__(self, id, contact):
        self.id = id
        self.date, self.time = "", ""
        self.fname, self.mname, self.lname, self.phone = "", "", "", ""
        self.contact = contact

    def record(self, path):
        with open(path, 'a') as f:
            line = " ".join([str(self.id), self.phone, self.fname, self.mname,
                             self.lname, self.date, ":".join(self.time.split("."))])
            f.write(line + '\n')
