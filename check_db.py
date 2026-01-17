"""
Script para verificar la base de datos y los registros biométricos.
"""
import psycopg2

def check_database():
    """Verifica la base de datos y muestra las tablas y registros"""
    try:
        conn = psycopg2.connect(
            host="localhost",
            port=5432,
            user="microadmin",
            password="12345678",
            database="face_db"
        )
        cursor = conn.cursor()
        
        print("=" * 80)
        print("📊 VERIFICACIÓN DE BASE DE DATOS")
        print("=" * 80)
        
        # Verificar conexión
        cursor.execute("SELECT current_database();")
        db_name = cursor.fetchone()[0]
        print(f"\n✅ Conectado a: {db_name}")
        
        # Listar todas las tablas
        cursor.execute("""
            SELECT table_name 
            FROM information_schema.tables 
            WHERE table_schema = 'public'
        """)
        tables = cursor.fetchall()
        
        print(f"\n📋 Tablas en la base de datos:")
        if tables:
            for table in tables:
                print(f"   - {table[0]}")
        else:
            print("   ⚠️  No hay tablas creadas aún")
        
        # Verificar tabla face_biometrics
        cursor.execute("""
            SELECT EXISTS (
                SELECT FROM information_schema.tables 
                WHERE table_schema = 'public' 
                AND table_name = 'face_biometrics'
            );
        """)
        table_exists = cursor.fetchone()[0]
        
        if table_exists:
            print(f"\n✅ Tabla 'face_biometrics' existe")
            
            # Contar registros
            cursor.execute("SELECT COUNT(*) FROM face_biometrics;")
            count = cursor.fetchone()[0]
            print(f"   Total de registros: {count}")
            
            if count > 0:
                # Mostrar registros
                cursor.execute("""
                    SELECT 
                        id,
                        user_id,
                        array_length(embedding, 1) as embedding_size,
                        created_at,
                        active
                    FROM face_biometrics
                    ORDER BY created_at DESC;
                """)
                
                rows = cursor.fetchall()
                
                print(f"\n📦 Registros biométricos:")
                print(f"{'ID':<40} {'User ID':<40} {'Embed':<6} {'Created At':<20} {'Active':<6}")
                print("-" * 120)
                for row in rows:
                    print(f"{str(row[0]):<40} {str(row[1]):<40} {str(row[2]):<6} {str(row[3]):<20} {str(row[4]):<6}")
                
                # Mostrar detalle del primer registro
                if len(rows) > 0:
                    cursor.execute("""
                        SELECT 
                            id,
                            user_id,
                            embedding[1:5] as first_5_values,
                            array_length(embedding, 1) as total_dimensions
                        FROM face_biometrics
                        LIMIT 1;
                    """)
                    detail = cursor.fetchone()
                    print(f"\n🔍 Detalle del primer embedding:")
                    print(f"   ID: {detail[0]}")
                    print(f"   User ID: {detail[1]}")
                    print(f"   Primeros 5 valores: {detail[2]}")
                    print(f"   Total dimensiones: {detail[3]}")
            else:
                print(f"\n⚠️  No hay registros aún. Usa el frontend o la API para registrar usuarios.")
        else:
            print(f"\n⚠️  Tabla 'face_biometrics' no existe")
            print(f"   La tabla se creará automáticamente al iniciar el servidor")
        
        # Ver estructura de la tabla
        if table_exists:
            cursor.execute("""
                SELECT 
                    column_name,
                    data_type,
                    is_nullable
                FROM information_schema.columns
                WHERE table_name = 'face_biometrics'
                ORDER BY ordinal_position;
            """)
            columns = cursor.fetchall()
            print(f"\n🏗️  Estructura de la tabla 'face_biometrics':")
            print(f"{'Column':<20} {'Type':<30} {'Nullable':<10}")
            print("-" * 60)
            for col in columns:
                print(f"{col[0]:<20} {col[1]:<30} {col[2]:<10}")
        
        cursor.close()
        conn.close()
        
        print("\n" + "=" * 80)
        print("✅ Verificación completada")
        print("=" * 80)
        
    except psycopg2.OperationalError as e:
        print(f"❌ Error de conexión:")
        print(f"   {str(e)}")
        print(f"\n⚠️  Verifica que PostgreSQL esté corriendo")
    except Exception as e:
        print(f"❌ Error: {str(e)}")


if __name__ == "__main__":
    check_database()
