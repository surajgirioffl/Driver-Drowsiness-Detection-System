# Data Dictionary

## Raw Features/Attributes

* If possible then normalize it during features extraction otherwise normalization will have to performed during pre-processing of data.

```json
{
    "left_ear": {
        "description": "Aspect ratio of top and bottom landmarks of left eye.",
        "why": "To detect if the eye is closed or open.",
        "more": "It will less if eye is closed.",
        "type": "float",
        "unit": null,
        "formula": "height of eye / width of eye",
        "example": 0.2
    },
    "right_ear": {
        "description": "Aspect ratio of top and bottom landmarks of right eye.",
        "why": "To detect if the eye is closed or open.",
        "more": "It will less if eye is closed.",
        "type": "float",
        "unit": null,
        "formula": "height of eye / width of eye",
        "example": 0.2
    },
    "avg_ear": {
        "description": "Average of left and right ear.",
        "why": "To detect if both eyes are closed or open.",
        "more": "It will less if eyes are closed.",
        "type": "float",
        "unit": null,
        "formula": "(left ear + right ear) / 2.0",
        "example": 0.2
    },
    
    "eye_distance": {
        "description": "Distance between the centers of both eyes.",
        "why": "To determine the distance of driver from the camera because it affect the size of the face landmarks and may lead to false predictions.",
        "more": "If driver is far from camera it will less and if driver is close it will more.",
        "type": "float",
        "unit": "pixels",
        "example": "150.0px",
        "warning": "It is source image depdent(due to pixel). So, must normalize it with respect to the image size. and make it unitless.",
        "normalization": "eye_distance / face_bbox_width"
    },
    "See rest of the features in the list below.": null
}
```

### Raw Features List in Table Format

| Feature Name          | Type   | Example Value | Description                                 |
| --------------------- | ------ | ------------- | ------------------------------------------- |
| `left_ear`            | float  | 0.32          | Left eye aspect ratio                       |
| `right_ear`           | float  | 0.34          | Right eye aspect ratio                      |
| `avg_ear`             | float  | 0.33          | Average EAR (main predictor)                |
| `eye_distance`        | float  | 124.5         | Distance between left and right eye centers |
| `face_bbox_width`     | float  | 210.0         | Face width in pixels                        |
| `face_bbox_height`    | float  | 180.0         | Face height in pixels                       |
| `face_bbox_area`      | float  | 37800.0       | Bounding box area (face_bbox_width * height)|
| `face_rotation_angle` | float  | 5.8           | Face left/right tilt angle                  |
| `eye_area_ratio`      | float  | 0.18          | Eye area relative to face size              |
| `is_drowsy`           | int    | 0 / 1         | Target variable for training                |

### Information about Raw Features

| Attribute Name            | Data Type | Range / Example | Purpose                                 | Optional/Required |
| ---------------------     | --------- | --------------- | --------------------------------------- | ----------------- |
| left\_ear                 | float     | 0.0 - 1.0       | Predictor (eye open/close detection)    | Required          |
| right\_ear                | float     | 0.0 - 1.0       | Predictor                               | Required          |
| avg\_ear                  | float     | 0.0 - 1.0       | Primary predictor                       | Required          |
| eye\_distance             | float     | 30 - 300 (px)   | Face alignment/distance check           | Recommended       |
| face\_bbox\_width         | float     | 100 - 500 (px)  | Face detection bounding box             | Recommended       |
| face\_bbox\_height        | float     | 100 - 500 (px)  | Face detection bounding box             | Recommended       |
| face\_bbox\_area          | float     | >10000 (px²)    | For scaling/normalization               | Optional          |
| face\_rotation\_angle     | float     | -30 to 30 (°)   | Head tilt detection                     | Optional          |
| eye\_area\_ratio          | float     | 0.05 - 0.5      | Normalization for small/large faces     | Optional          |
| is_drowsy                 | int       | 0 or 1          | Target value for supervised ML training | Required          |

* `bbox` is a box that contains the face in the image.
  * It is the smallest rectangle that can enclose the face.
  * It is also known as bounding box.
  * It is defined by its top-left and bottom-right corners.
  * It is used to detect the face in the image.
  * Bounding box is small if face is far from camera or within image and large if face is close to camera or within image.
  * See this:

    | Term             | Meaning                   | Formula                         |
    | ---------------- | ------------------------- | ------------------------------- |
    | `bbox_xmin`      | Smallest x-coordinate     | min(all landmark x coordinates) |
    | `bbox_xmax`      | Largest x-coordinate      | max(all landmark x coordinates) |
    | `bbox_ymin`      | Smallest y-coordinate     | min(all landmark y coordinates) |
    | `bbox_ymax`      | Largest y-coordinate      | max(all landmark y coordinates) |
    | **bbox\_width**  | Rectangle's width(Face width in Px)         | `bbox_xmax - bbox_xmin`         |
    | **bbox\_height** | Rectangle's height(Face height in Px)        | `bbox_ymax - bbox_ymin`         |
    | **bbox\_area**   | Rectangle's area(Face total px area)          | `bbox_width * bbox_height`      |

>
> * **Note**
> * Note that: If we store raw features directly in database then normalization is required.
> * Here, normalization is done to make the features unitless and independent of the image size.
> * During preprocess, we can normalize the features using formulas or we can do it while extracting features.
>
---
---

## Final Features List

| Feature Name          | Final Form                                  | Meaning                                      |
| --------------------- | ------------------------------------------- | -------------------------------------------- |
| left\_ear             | as-is                                       | Eye open/close                               |
| right\_ear            | as-is                                       | Eye open/close                               |
| avg\_ear              | as-is                                       | Eye open/close                               |
| eye\_distance\_ratio  | eye\_distance / face\_bbox\_width           | Adjusted eye spacing regardless of face size |
| face\_bbox\_ratio     | face\_bbox\_area / (image\_width \* height) | Size of face relative to full image          |
| face\_rotation\_angle | degrees                                     | Head tilt (left/right)                       |
| eye\_area\_ratio      | eye\_area / face\_bbox\_area                | size of eye with respect to face area        |
| is\_drowsy            | as-is                                       | Target variable for training                 |

## About

* Nomalization is done to make the features unitless and independent of the image size.
* In final features list, the features are adjusted to be more robust against variations in image size and face distance.
  * Means they all are unitless and independent of the image size.
  * So, they all are normalized.
  * If we don't do it here then we have do it while pre-processing the data.
