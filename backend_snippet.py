@app.route('/api/v1/detect_frame', methods=['POST'])
@token_required
def detect_frame_endpoint():
    if 'image' not in request.files:
        return jsonify({'error': 'No image provided'}), 400
    
    try:
        # Read image
        file = request.files['image']
        img_bytes = file.read()
        nparr = np.frombuffer(img_bytes, np.uint8)
        frame = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if frame is None:
            return jsonify({'error': 'Invalid image'}), 400

        # Run detection
        # Re-using the global detect_objects function if available, otherwise simplified logic
        active_model = loaded_models.get(active_model_name)
        
        detections = []
        if active_model:
            results = active_model(frame, verbose=False)
            
            for r in results:
                boxes = r.boxes
                for box in boxes:
                    x1, y1, x2, y2 = box.xyxy[0].tolist()
                    conf = float(box.conf[0])
                    cls_id = int(box.cls[0])
                    cls_name = active_model.names[cls_id]
                    
                    detections.append({
                        'class': cls_name,
                        'confidence': conf,
                        'bbox': [x1, y1, x2, y2],
                        'model': active_model_name
                    })
        
        return jsonify(detections)

    except Exception as e:
        print(f"Frame detection error: {e}")
        return jsonify({'error': str(e)}), 500
