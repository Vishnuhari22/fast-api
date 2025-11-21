from fastapi import FastAPI, Response, status, HTTPException
from fastapi.params import Body
from pydantic import BaseModel
from typing import Optional
from random import randrange

app = FastAPI()

class Post(BaseModel): #Used for schema validation so that users cannot randomly send data in any order and we are enforcing a schema
    title: str
    content: str
    published: bool = True #default to True if user doesn't specify explicitly
    rating: Optional[int] = None #Fully optional value, if not specified then defaaults to None

my_posts = [{"title":"Title for post 1", "content":"Content for post 1","id":1}, {
    "title":"Favourite foods", "content":"I like pizza", "id":2
}] #Storing posts in memory for now since we aren't using database till now; id field is required for updating (CRUD) and all, database have id fields

def find_post(id): #Helper Function
    for p in my_posts:
        if p["id"] == id:
            return p
        
def find_post_index(id): #Helper Function
    for i, p in enumerate(my_posts):
        if p['id'] == id:
            return i

@app.get("/")
async def root():
    return {"message": "Hello World!!!!"}

@app.get("/posts")
def get_posts():
    return {"Data":my_posts} #returns array in json; check postman

#CREATE POST
@app.post("/posts", status_code=status.HTTP_201_CREATED)
def create_post(post: Post):
    post_dict  = post.model_dump() #Converting Pydantic model to dictionary function earlier Pydantic versions had dict()
    post_dict["id"] = randrange(0,100000) #setting up unique ID hardcoded way since DB not used till now
    my_posts.append(post_dict)
    return {"data": post_dict} #Whenever frontend sends data, it is updated in DB and API returns the message along with ID, that is the general working of API

#Function to retrieve a single post
@app.get("/posts/{id}")
def get_post(id: int, response: Response): #FastAPI has validation, auto converts to int using this step and also proper error when not convertible strings
#Response parameter is to set Status code as 404 when IDs not available are requested instead of showing 200 OK and thereby providing a good feedback to frontend
    post = find_post(id)
    if not post:
        #response.status_code = 404
        #response.status_code = status.HTTP_404_NOT_FOUND #Instead of hardcoding 404
        #return {"message": f"post with id: {id} not available"}
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"post with id: {id} not available") #Better way
    return {"Required post": post}

#NOTE : Structure the APIs carefully because FastAPI works top-down and accidental matches with URL can raise unintended responses

#DELETE POST
@app.delete("/posts/{id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_post(id: int):
    i = find_post_index(id)
    if i == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with given id: {id} not found")
    my_posts.pop(i)
    return Response(status_code=status.HTTP_204_NO_CONTENT) #If we give any message as return, then an error might occur in terminal because 204 doesn't actually function by returning anything after success, therefore we gave it as Response of 204


#UPDATE POST
@app.put("/posts/{id}")
def update_post(id: int, post: Post):
    i = find_post_index(id)
    if i == None:
        raise HTTPException(status_code=status.HTTP_404_NOT_FOUND, detail=f"Post with given id: {id} not found")
    
    post_dict = post.model_dump()
    post_dict["id"] = id
    my_posts[i] = post_dict

    return {"data" : post_dict}