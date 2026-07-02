from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from datetime import date
app = FastAPI()
rooms = [
    {"id": 1, "code": "R101", "name": "Room 101", "capacity": 30, "status": "AVAILABLE"},
    {"id": 2, "code": "R102", "name": "Room 102", "capacity": 20, "status": "AVAILABLE"},
    {"id": 3, "code": "R103", "name": "Room 103", "capacity": 40, "status": "MAINTENANCE"}
]

bookings = [
    {"id": 1, "room_id": 1, "class_name": "Python Basic", "student_count": 25, "date": date(2026, 7, 1), "slot": "MORNING"}
]

class Room(BaseModel):
    code: str
    name: str
    capacity: int
    status: str

class Booking(BaseModel):
    room_id: int
    class_name: str
    student_count: int
    date: date
    slot: str

def get_room_by_id(room_id: int):
    for r in rooms:
        if r["id"] == room_id:
            return r
    raise HTTPException(status_code=404, detail="Room not found")

@app.post("/rooms")
def add_room(room: Room):
    # Kiểm tra quy tắc
    if not room.name: raise HTTPException(400, "Tên phòng không được rỗng")
    if room.capacity <= 0: raise HTTPException(400, "Sức chứa phải > 0")
    if room.status not in ["AVAILABLE", "IN_USE", "MAINTENANCE"]: raise HTTPException(400, "Trạng thái không hợp lệ")
    if any(r["code"] == room.code for r in rooms): raise HTTPException(400, "Mã phòng đã tồn tại")
    new_room = room.dict()
    new_room["id"] = len(rooms) + 1
    rooms.append(new_room)
    return new_room

@app.get("/rooms")
def list_rooms(keyword: str = "", status: str = "", min_capacity: int = 0):
    result = rooms
    if keyword:
        result = [r for r in result if keyword.lower() in r["code"].lower() or keyword.lower() in r["name"].lower()]
    if status:
        result = [r for r in result if r["status"] == status]
    if min_capacity > 0:
        result = [r for r in result if r["capacity"] >= min_capacity]
    return result

@app.get("/rooms/{room_id}")
def read_room(room_id: int):
    return get_room_by_id(room_id)

@app.put("/rooms/{room_id}")
def update_room(room_id: int, room: Room):
    target = get_room_by_id(room_id)
    if any(r["code"] == room.code and r["id"] != room_id for r in rooms): 
        raise HTTPException(400, "Mã phòng đã tồn tại")
    target.update(room.dict())
    return target

@app.delete("/rooms/{room_id}")
def delete_room(room_id: int):
    target = get_room_by_id(room_id)
    rooms.remove(target)
    return {"message": "Đã xóa phòng"}

@app.post("/room-bookings")
def book_room(b: Booking):
    if b.student_count <= 0: raise HTTPException(400, "Số học viên phải > 0")
    if b.slot not in ["MORNING", "AFTERNOON", "EVENING"]: raise HTTPException(400, "Ca học không hợp lệ")
    room = get_room_by_id(b.room_id)
    if room["status"] != "AVAILABLE": raise HTTPException(400, "Phòng không ở trạng thái AVAILABLE")
    if b.student_count > room["capacity"]: raise HTTPException(400, "Vượt quá sức chứa của phòng")
    for bk in bookings:
        if bk["room_id"] == b.room_id and bk["date"] == b.date and bk["slot"] == b.slot:
            raise HTTPException(400, "Phòng đã có lớp đặt vào thời gian này")
    new_booking = b.dict()
    new_booking["id"] = len(bookings) + 1
    bookings.append(new_booking)
    return new_booking

@app.get("/room-bookings")
def list_bookings():
    return bookings