from fastapi import APIRouter, Body, Path, Query, HTTPException, UploadFile, File
from app.requests.contact import CreateContactRequest
from app.config.mongodb import collections
from bson import ObjectId
from app.helpers.convert import str_object_id
from app.responses.contact import ContactResponse

import math
import re
import uuid
import os

contact_router = APIRouter(tags=['Contacts'], prefix='/api/v1/contacts')

@contact_router.post('', summary='Create a Contact')
def create_contacts(body: CreateContactRequest = Body()):
    collections('contacts').insert_one({
        'first_name': body.first_name,
        'last_name': body.last_name,
        'nick_name': body.nick_name,
        'phone': body.phone,
        'email': str(body.email),
        'facebook_url': str(body.facebook_url)
    })
    return "Create Contacts Successfully"

@contact_router.get('', summary='Get All Contacts')
def get_contacts(
    page: int = Query(1, ge=1),
    size: int = Query(10, ge=1),
    search: str | None = Query(None, min_length=1, max_length=50)
):
    skip = (page - 1) * size
    if search is not None: 
        safe_search = re.escape(search)
        filter = {
            '$or': [
                {'first_name': {'$regex': safe_search, '$options': 'i'}},
                {'last_name': {'$regex': safe_search, '$options': 'i'}},
                {'phone': {'$regex': safe_search, '$options': 'i'}},
            ]
        }
    else: 
        filter = {}
    contacts = collections('contacts').find(filter).sort('first_name', 1).skip(skip).limit(size)
    total = collections('contacts').count_documents(filter)
    pages = math.ceil(total / size)
    host = os.getenv('APP_HOST', 'http://localhost:8000')
    list_contacts = [
        ContactResponse(
            id= str(contact['_id']),
            first_name= contact['first_name'],
            last_name= contact['last_name'],
            nick_name= contact['nick_name'],
            phone= contact['phone'],
            email= contact['email'],
            facebook_url= contact['facebook_url'],
            avatar= f'{host}/storage/{contact.get('avatar', 'no_avatar.png')}'
    ) for contact in contacts]

    # for contact in contacts:
    #     temp = ContactResponse(
    #         id= str(contact['_id']),
    #         first_name= contact['first_name'],
    #         last_name= contact['last_name'],
    #         nick_name= contact['nick_name'],
    #         phone= contact['phone'],
    #         email= contact['email'],
    #         facebook_url= contact['facebook_url']
    #     )
    #     list_contacts.append(temp)
    return {
        'items': list_contacts,
        'pagination': {
            'total': total,
            'pages': pages,
            'size': size,
            'current_page': page
        }
    }

@contact_router.get('/{id}', summary='Get a Contact Details by ID', response_model=ContactResponse)
def get_contact(id: str = Path(..., max_length=50)):
    oid = str_object_id(id)
    if oid is None:
        raise HTTPException(400, 'ID is invalid.')
    contact = collections('contacts').find_one({'_id': oid})
    if contact is None:
        raise HTTPException(404, 'Contact not found.')
    host = os.getenv('APP_HOST', 'http://localhost:8000')
    return ContactResponse(
        id= str(contact['_id']),
        first_name= contact['first_name'],
        last_name= contact['last_name'],
        nick_name= contact['nick_name'],
        phone= contact['phone'],
        email= contact['email'],
        facebook_url= contact['facebook_url'],
        avatar= f'{host}/storage/{contact.get('avatar', 'no_avatar.png')}'
    )

@contact_router.put('/{id}', summary='Update a Contact')
def update_contact(id: str = Path(..., max_length=50), body: CreateContactRequest = Body()):
    oid = str_object_id(id)
    if oid is None:
        raise HTTPException(400, 'ID is invalid.')
    contact = collections('contacts').find_one({'_id': oid})
    if contact is None:
        raise HTTPException(404, 'Contact not found.')

    # Update the contact
    collections('contacts').update_one({'_id': oid}, {'$set': {
        'first_name': body.first_name,
        'last_name': body.last_name,
        'nick_name': body.nick_name,
        'phone': body.phone,
        'email': str(body.email),
        'facebook_url': str(body.facebook_url)
    }})
    return "Update a Contact Successfully"

@contact_router.delete('/{id}', summary='Delete a Contact')
def delete_contact(id: str = Path(..., max_length=50)):
    oid = str_object_id(id)
    if oid is None:
        raise HTTPException(400, 'ID is invalid.')
    contact = collections('contacts').find_one({'_id': oid})
    if contact is None:
        raise HTTPException(404, 'Contact not found.')
    collections('contacts').delete_one({'_id': oid})
    return "Delete a Contact Successfully"

@contact_router.post('/avatar/{id}', summary='Upload Avatar for a Contact')
async def upload_avatar(id: str = Path(..., max_length=50), avatar: UploadFile = File(...)):
    oid = str_object_id(id)
    if oid is None:
        raise HTTPException(400, 'ID is invalid.')
    contact = collections('contacts').find_one({'_id': oid})
    if contact is None:
        raise HTTPException(404, 'Contact not found.')
    
    # Validate the uploaded file
    if avatar.content_type not in ['image/jpeg', 'image/png']:
        raise HTTPException(400, 'Invalid file type. Only JPEG and PNG are allowed.')
    if avatar.size > 2 * 1024 * 1024:  # 2MB limit
        raise HTTPException(400, 'File size exceeds the limit of 2MB.')

    contents = await avatar.read()
    new_name = f'{uuid.uuid4()}_{avatar.filename}'
    file_path = f'storage/{new_name}'

    f = open(file_path, 'wb')
    f.write(contents)
    f.close()

    collections('contacts').update_one({'_id': oid}, {'$set': {'avatar': new_name}})
    host = os.getenv('APP_HOST', 'http://localhost:8000')
    return {
        'avatar_url': f'{host}/{file_path}',
        'message': 'Avatar uploaded successfully.'
    }
    
