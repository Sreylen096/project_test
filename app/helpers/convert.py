from bson import ObjectId

def str_object_id(id: str) -> ObjectId | None:
    try:
        oid = ObjectId(id)
        return oid
    except Exception as e:
        return None