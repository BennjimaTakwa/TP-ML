pipeline {
    agent any

    options {
        timestamps()
        disableConcurrentBuilds()
    }

    stages {
        stage('Install') {
            steps {
                sh 'python3 -m venv venv'
                sh 'venv/bin/pip install -r requirements.txt -r requirements-dev.txt'
            }
        }

        stage('Train') {
            steps {
                sh 'venv/bin/python train_ci.py'
            }
        }

        stage('Tests') {
            steps {
                sh 'venv/bin/pytest test_ci.py -v --junitxml=report.xml'
            }
            post {
                always {
                    junit 'report.xml'
                }
            }
        }

        stage('Docker image') {
            steps {
                sh 'docker build -t churn-api:$BUILD_NUMBER .'
            }
        }

        stage('Publish to GHCR') {
            when { branch 'develop' }
            steps {
                withCredentials([usernamePassword(credentialsId: 'github-pat', usernameVariable: 'GH_USER', passwordVariable: 'GH_TOKEN')]) {
                    sh '''
                        echo "$GH_TOKEN" | docker login ghcr.io -u "$GH_USER" --password-stdin
                        IMAGE=ghcr.io/$(echo "$GH_USER" | tr A-Z a-z)/churn-api:jenkins-$BUILD_NUMBER
                        docker tag churn-api:$BUILD_NUMBER "$IMAGE"
                        docker push "$IMAGE"
                    '''
                }
            }
            post {
                always {
                    sh 'docker logout ghcr.io'
                }
            }
        }
    }

    post {
        success {
            echo 'Pipeline completed successfully'
        }
        failure {
            echo 'Pipeline failed: open the log of the red stage'
        }
    }
}
