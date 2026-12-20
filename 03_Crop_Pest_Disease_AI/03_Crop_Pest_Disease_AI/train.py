import argparse, tensorflow as tf
from tensorflow.keras import layers
p=argparse.ArgumentParser(description="Train EfficientNetB0 on a folder-per-class image dataset.")
p.add_argument("--data",required=True,help="Dataset root with one folder per class")
p.add_argument("--epochs",type=int,default=5); args=p.parse_args()
train=tf.keras.utils.image_dataset_from_directory(args.data,validation_split=.2,subset="training",seed=42,image_size=(224,224),batch_size=32)
val=tf.keras.utils.image_dataset_from_directory(args.data,validation_split=.2,subset="validation",seed=42,image_size=(224,224),batch_size=32)
class_names=train.class_names
base=tf.keras.applications.EfficientNetB0(include_top=False,weights="imagenet",input_shape=(224,224,3)); base.trainable=False
inputs=tf.keras.Input((224,224,3)); x=base(inputs,training=False); x=layers.GlobalAveragePooling2D()(x); x=layers.Dropout(.25)(x); outputs=layers.Dense(len(class_names),activation="softmax")(x)
model=tf.keras.Model(inputs,outputs); model.compile(optimizer="adam",loss="sparse_categorical_crossentropy",metrics=["accuracy"])
model.fit(train,validation_data=val,epochs=args.epochs); model.save("crop_disease_efficientnet.keras")
with open("class_labels.txt","w",encoding="utf-8") as f: f.write("\\n".join(class_names))
print("Saved model and ordered class_labels.txt")
